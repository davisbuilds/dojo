#!/bin/bash

# WHY: kept separate from the stop hook so protected branches can hold local
# commits without forcing a push. Written for bash 3.2 (macOS /bin/bash): no
# mapfile, no `\n` in sed.

input=$(cat)

tool_name=$(echo "$input" | jq -r '.tool_name // empty')
[[ "$tool_name" == "Bash" ]] || exit 0

command=$(echo "$input" | jq -r '.tool_input.command // empty')
[[ -n "$command" ]] || exit 0

command_has_override() {
  [[ "$command" =~ (^|[[:space:]])DOJO_ALLOW_PROTECTED_PUSH=1([[:space:]]|$) ]]
}

resolve_protected_branches() {
  local configured default_branch
  configured="${DOJO_PROTECTED_BRANCHES:-main}"
  default_branch=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)
  default_branch=${default_branch#origin/}
  if [[ -n "$default_branch" && " $configured " != *" $default_branch "* ]]; then
    configured="$configured $default_branch"
  fi
  printf '%s\n' "$configured" | tr ' ' '\n' | awk 'NF' | sort -u
}

expansion_placeholder=__DOJO_SHELL_EXPANSION__
substitution_re='\$\(([^()]*)\)'
backtick_re='`([^`]*)`'

substitution_value() {
  local -a words
  read -ra words <<< "$1"
  case "${words[*]}" in
    "git branch --show-current"|"git rev-parse --abbrev-ref HEAD"|"git symbolic-ref --short HEAD") printf 'HEAD' ;;
    *) printf '%s' "$expansion_placeholder" ;;
  esac
}

collapse_substitutions() {
  local text="$1" inner whole nested=""
  while [[ "$text" =~ $substitution_re || "$text" =~ $backtick_re ]]; do
    whole="${BASH_REMATCH[0]}"
    inner="${BASH_REMATCH[1]}"
    nested="$nested$inner"$'\n'
    text="${text/"$whole"/$(substitution_value "$inner")}"
  done
  printf '%s\n%s' "$text" "$nested"
}

extract_push_args() {
  local segment="$1"
  local -a tokens
  segment=${segment//\"/}
  segment=${segment//\'/}
  segment=${segment//\\/}
  read -ra tokens <<< "$segment"
  local n=${#tokens[@]}
  local i=0

  while (( i < n )); do
    case "${tokens[$i]}" in
      git|*/git) break ;;
    esac
    i=$((i + 1))
  done
  (( i < n )) || return 1
  i=$((i + 1))

  while (( i < n )); do
    case "${tokens[$i]}" in
      -C|-c|--git-dir|--work-tree|--namespace|--super-prefix|--exec-path) i=$((i + 2)) ;;
      -*) i=$((i + 1)) ;;
      *) break ;;
    esac
  done
  (( i < n )) || return 1
  [[ "${tokens[$i]}" == push ]] || return 1

  i=$((i + 1))
  local out=""
  while (( i < n )); do
    out="$out${tokens[$i]} "
    i=$((i + 1))
  done
  printf '%s' "$out"
  return 0
}

command_has_override && exit 0

set -f
line_continuation=$'\\\n'
joined_command="${command//"$line_continuation"/ }"
segments_raw=$(collapse_substitutions "$joined_command" | tr ';|&()' '\n\n\n\n\n')

current_branch=$(git branch --show-current 2>/dev/null)
protected_list=$(resolve_protected_branches)

while IFS= read -r segment; do
  push_args=$(extract_push_args "$segment") || continue

  positionals=""
  pushes_all=0
  repo_option=0
  skip_next=0
  for tok in $push_args; do
    if [[ "$skip_next" == "1" ]]; then skip_next=0; continue; fi
    case "$tok" in
      --all|--mirror) pushes_all=1 ;;
      --repo) repo_option=1; skip_next=1 ;;
      --repo=*) repo_option=1 ;;
      -o|--push-option|--receive-pack|--exec) skip_next=1 ;;
      -*) ;;
      *) positionals="$positionals $tok" ;;
    esac
  done

  set -- $positionals
  has_refspec=0
  [[ $# -gt 1 ]] && has_refspec=1

  destinations=""
  idx=0
  for p in $positionals; do
    idx=$((idx + 1))
    [[ "$idx" -eq 1 && "$repo_option" == "0" ]] && continue
    p="${p#+}"
    dst="${p##*:}"
    dst="${dst#refs/heads/}"
    if [[ "$dst" == *'$'* || "$dst" == *"$expansion_placeholder"* ]]; then
      echo "Cannot tell which branch '${dst//$expansion_placeholder/\$(...)}' names because it depends on shell expansion. Spell the destination branch literally so the protected-branch guard can check it." >&2
      exit 2
    fi
    if [[ "$dst" == "HEAD" || "$dst" == "@" ]]; then dst="$current_branch"; fi
    destinations="$destinations $dst"
  done

  for branch in $protected_list; do
    [[ -n "$branch" ]] || continue
    targeted=0

    for dst in $destinations; do
      [[ "$dst" == "$branch" ]] && targeted=1
    done

    [[ "$pushes_all" == "1" ]] && targeted=1

    if [[ "$has_refspec" == "0" && "$current_branch" == "$branch" ]]; then
      targeted=1
    fi

    if [[ "$targeted" == "1" ]]; then
      echo "Pushes to protected branch '$branch' require explicit human approval. Re-run with DOJO_ALLOW_PROTECTED_PUSH=1 in the command once the user has approved that exact push." >&2
      exit 2
    fi
  done
done <<< "$segments_raw"

exit 0
