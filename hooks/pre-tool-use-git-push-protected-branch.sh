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
token_separator=$'\037'
unbalanced_marker=$'\036'

# WHY: shell words are lexed with quoting intact so quoted text stays data
# (`rg 'git push origin main'`) while quoted refs still resolve to branch names.
# When a quote, substitution or heredoc never closes, the lexer may have
# swallowed a real command, so the quote-stripped scan runs as well.
split_commands() {
  printf '%s' "$1" | awk -v us="$token_separator" -v sq="'" -v placeholder="$expansion_placeholder" -v unbalanced_marker="$unbalanced_marker" '
    function flush_token() {
      if (have) {
        gsub(/\n/, " ", tok)
        seg = seg (ntok ? us : "") tok
        ntok++
      }
      tok = ""
      have = 0
    }
    function end_segment() {
      flush_token()
      if (ntok) print seg
      seg = ""
      ntok = 0
    }
    function substitution(inner,   norm) {
      queue[++qtail] = inner
      norm = inner
      gsub(/[ \t\n]+/, " ", norm)
      sub(/^ /, "", norm)
      sub(/ $/, "", norm)
      if (norm == "git branch --show-current" || norm == "git rev-parse --abbrev-ref HEAD" || norm == "git symbolic-ref --short HEAD") return "HEAD"
      return placeholder
    }
    function close_paren(s, start, n,   j, d, iq, depth, prev) {
      depth = 1
      iq = ""
      prev = "("
      for (j = start; j <= n; j++) {
        d = substr(s, j, 1)
        if (iq == sq) {
          if (d == sq) iq = ""
        } else if (d == "\\") {
          j++
        } else if (iq == "ansi") {
          if (d == sq) iq = ""
        } else if (iq == "" && d == "$" && substr(s, j + 1, 1) == sq) {
          iq = "ansi"
          j++
        } else if (iq == "\"") {
          if (d == "\"") iq = ""
        } else if (d == sq || d == "\"") {
          iq = d
        } else if (d == "#" && index(" \t\n(;|&", prev)) {
          while (j < n && substr(s, j + 1, 1) != "\n") j++
        } else if (d == "(") {
          depth++
        } else if (d == ")") {
          depth--
          if (depth == 0) return j
        }
        prev = d
      }
      unbalanced = 1
      return n + 1
    }
    function close_backtick(s, i, n,   j) {
      j = index(substr(s, i + 1), "`")
      if (j == 0) {
        unbalanced = 1
        return n + 1
      }
      return i + j
    }
    function scan_substitutions(s,   n, i, c, j) {
      n = length(s)
      for (i = 1; i <= n; i++) {
        c = substr(s, i, 1)
        if (c == "\\") {
          i++
        } else if (c == "$" && substr(s, i + 1, 1) == "(") {
          j = close_paren(s, i + 2, n)
          substitution(substr(s, i + 2, j - i - 2))
          i = j
        } else if (c == "`") {
          j = close_backtick(s, i, n)
          substitution(substr(s, i + 1, j - i - 1))
          i = j
        }
      }
    }
    function read_heredocs(s, i, n,   k, j, line, cmp, body, found) {
      for (k = heredocs_done + 1; k <= heredocs; k++) {
        body = ""
        found = 0
        while (i < n) {
          j = index(substr(s, i + 1), "\n")
          if (j == 0) {
            line = substr(s, i + 1)
            i = n
          } else {
            line = substr(s, i + 1, j - 1)
            i += j
          }
          cmp = line
          if (heredoc_strip[k]) sub(/^\t+/, "", cmp)
          if (cmp == heredoc_delim[k]) {
            found = 1
            break
          }
          body = body line "\n"
        }
        if (!found) unbalanced = 1
        if (!heredoc_quoted[k]) scan_substitutions(body)
      }
      heredocs_done = heredocs
      return i
    }
    function lex(s,   n, i, c, d, q, j, delim, quoted) {
      n = length(s)
      q = ""
      heredocs = 0
      heredocs_done = 0
      for (i = 1; i <= n; i++) {
        c = substr(s, i, 1)
        if (q == sq) {
          if (c == sq) q = ""
          else tok = tok c
          continue
        }
        if (q == "ansi") {
          if (c == sq) {
            q = ""
          } else if (c == "\\") {
            i++
            tok = tok substr(s, i, 1)
          } else {
            tok = tok c
          }
          continue
        }
        if (q == "" && c == "$" && substr(s, i + 1, 1) == sq) {
          q = "ansi"
          have = 1
          i++
          continue
        }
        if (c == "\\") {
          i++
          d = substr(s, i, 1)
          if (d == "\n") continue
          if (q == "\"" && index("\"\\$`", d) == 0) tok = tok c
          tok = tok d
          have = 1
          continue
        }
        if (c == "$" && substr(s, i + 1, 1) == "(") {
          j = close_paren(s, i + 2, n)
          tok = tok substitution(substr(s, i + 2, j - i - 2))
          have = 1
          i = j
          continue
        }
        if (c == "`") {
          j = close_backtick(s, i, n)
          tok = tok substitution(substr(s, i + 1, j - i - 1))
          have = 1
          i = j
          continue
        }
        if (q == "\"") {
          if (c == "\"") q = ""
          else tok = tok c
          continue
        }
        if (c == sq || c == "\"") {
          q = c
          have = 1
          continue
        }
        if (c == "<" && substr(s, i + 1, 1) == "<" && substr(s, i + 2, 1) != "<" && (i == 1 || substr(s, i - 1, 1) != "<")) {
          flush_token()
          i += 2
          heredocs++
          heredoc_strip[heredocs] = 0
          if (substr(s, i, 1) == "-") {
            heredoc_strip[heredocs] = 1
            i++
          }
          while (i <= n && index(" \t", substr(s, i, 1))) i++
          delim = ""
          quoted = 0
          while (i <= n) {
            d = substr(s, i, 1)
            if (index(" \t\n;|&()<>", d)) break
            if (d == sq || d == "\"" || d == "\\") quoted = 1
            else delim = delim d
            i++
          }
          heredoc_delim[heredocs] = delim
          heredoc_quoted[heredocs] = quoted
          i--
          continue
        }
        if (c == " " || c == "\t") {
          flush_token()
          continue
        }
        if (c == "\n") {
          end_segment()
          if (heredocs > heredocs_done) i = read_heredocs(s, i, n)
          continue
        }
        if (index(";|&()", c)) {
          end_segment()
          continue
        }
        if (c == "#" && !have) {
          while (i < n && substr(s, i + 1, 1) != "\n") i++
          continue
        }
        tok = tok c
        have = 1
      }
      if (q != "" || heredocs > heredocs_done) unbalanced = 1
      end_segment()
    }
    { text = text (NR > 1 ? "\n" : "") $0 }
    END {
      lex(text)
      for (k = 1; k <= qtail; k++) lex(queue[k])
      if (unbalanced) print unbalanced_marker
    }
  '
}

check_stripped_text() {
  local text="$1" segment
  local -a tokens
  text=${text//\"/}
  text=${text//\'/}
  text=${text//\\/}
  while IFS= read -r segment; do
    read -ra tokens <<< "$segment"
    (( ${#tokens[@]} )) && check_push "${tokens[@]}"
  done <<< "$(printf '%s' "$text" | tr ';|&()`' '\n\n\n\n\n\n')"
}


block() {
  echo "$1" >&2
  exit 2
}

check_push() {
  local -a tokens=("$@")
  local n=${#tokens[@]} i=0 tok

  while (( i < n )); do
    case "${tokens[$i]}" in
      git|*/git) break ;;
    esac
    i=$((i + 1))
  done
  (( i < n )) || return 0
  i=$((i + 1))

  while (( i < n )); do
    case "${tokens[$i]}" in
      -C|-c|--git-dir|--work-tree|--namespace|--super-prefix|--exec-path) i=$((i + 2)) ;;
      -*) i=$((i + 1)) ;;
      *) break ;;
    esac
  done
  (( i < n )) || return 0
  [[ "${tokens[$i]}" == push ]] || return 0
  i=$((i + 1))

  local -a positionals=()
  local pushes_all=0 repo_option=0 options_done=0
  while (( i < n )); do
    tok="${tokens[$i]}"
    i=$((i + 1))
    if [[ "$options_done" == "1" ]]; then
      positionals+=("$tok")
      continue
    fi
    case "$tok" in
      --) options_done=1 ;;
      --all|--mirror) pushes_all=1 ;;
      --repo) repo_option=1; i=$((i + 1)) ;;
      --repo=*) repo_option=1 ;;
      -o|--push-option|--receive-pack|--exec) i=$((i + 1)) ;;
      -*) ;;
      *) positionals+=("$tok") ;;
    esac
  done

  local -a destinations=()
  local idx dst first=1
  [[ "$repo_option" == "1" ]] && first=0
  for (( idx = first; idx < ${#positionals[@]}; idx++ )); do
    dst="${positionals[$idx]#+}"
    dst="${dst##*:}"
    dst="${dst#refs/heads/}"
    if [[ "$dst" == *'$'* || "$dst" == *"$expansion_placeholder"* ]]; then
      block "Cannot tell which branch '${dst//$expansion_placeholder/\$(...)}' names because it depends on shell expansion. Spell the destination branch literally so the protected-branch guard can check it."
    fi
    if [[ "$dst" == "HEAD" || "$dst" == "@" ]]; then dst="$current_branch"; fi
    destinations+=("$dst")
  done

  local branch targeted
  for branch in $protected_list; do
    [[ -n "$branch" ]] || continue
    targeted=$pushes_all
    for dst in ${destinations[@]+"${destinations[@]}"}; do
      [[ "$dst" == "$branch" ]] && targeted=1
    done
    if (( ${#positionals[@]} <= 1 )) && [[ "$current_branch" == "$branch" ]]; then
      targeted=1
    fi
    if [[ "$targeted" == "1" ]]; then
      block "Pushes to protected branch '$branch' require explicit human approval. Re-run with DOJO_ALLOW_PROTECTED_PUSH=1 in the command once the user has approved that exact push."
    fi
  done
}

check_wrapped_scripts() {
  local depth=$1
  shift
  local -a tokens=("$@")
  local n=${#tokens[@]} i=0 j
  while (( i < n )); do
    case "${tokens[$i]}" in
      command|exec|sudo|env|nohup|time|nice|-*|[A-Za-z_]*=*) i=$((i + 1)) ;;
      *) break ;;
    esac
  done
  (( i < n )) || return 0
  case "${tokens[$i]}" in
    eval)
      check_command "${tokens[*]:$((i + 1))}" "$((depth + 1))"
      ;;
    bash|sh|zsh|dash|ksh|*/bash|*/sh|*/zsh|*/dash|*/ksh)
      for (( j = i + 1; j < n - 1; j++ )); do
        case "${tokens[$j]}" in
          --*) ;;
          -*c*) check_command "${tokens[$((j + 1))]}" "$((depth + 1))"; return ;;
          -*) ;;
          *) return ;;
        esac
      done
      ;;
  esac
}

check_command() {
  local text="$1" depth="$2" lines line
  local -a tokens
  (( depth <= 3 )) || return 0
  lines=$(split_commands "$text")
  while IFS= read -r line; do
    [[ -n "$line" ]] || continue
    if [[ "$line" == "$unbalanced_marker" ]]; then
      check_stripped_text "$text"
      continue
    fi
    IFS="$token_separator" read -ra tokens <<< "$line"
    check_wrapped_scripts "$depth" "${tokens[@]}"
    check_push "${tokens[@]}"
  done <<< "$lines"
}

command_has_override && exit 0

set -f
current_branch=$(git branch --show-current 2>/dev/null)
protected_list=$(resolve_protected_branches)

check_command "$command" 0
exit 0
