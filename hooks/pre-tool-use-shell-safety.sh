#!/bin/bash

# WHY: warns and never blocks. Each construct is legitimate in some form, and a
# false positive that stops work costs more than the trap it prevents. It fails
# open at every step because it runs ahead of every Bash call on the machine.
# Written for bash 3.2 (macOS /bin/bash): no mapfile, no associative arrays.

input=$(cat 2>/dev/null) || exit 0
[[ -n "$input" ]] || exit 0

command -v jq >/dev/null 2>&1 || exit 0

tool_name=$(echo "$input" | jq -r '.tool_name // empty' 2>/dev/null) || exit 0
[[ "$tool_name" == "Bash" ]] || exit 0

command=$(echo "$input" | jq -r '.tool_input.command // empty' 2>/dev/null) || exit 0
[[ -n "$command" ]] || exit 0

warnings=""

# WHY: single-quoted text is never expanded and is usually a search pattern, so
# scanning it warned about patterns that merely mention a trap. An apostrophe in
# double quotes or a heredoc is not a delimiter, and single-quote state resets
# per line so a misread quote can hide at most the rest of its own line.
# keep_esc leaves a dropped string's backslash-letter escapes in place, read as
# the command receives them (in double quotes the shell halves a doubled
# backslash): a regex check needs them, and keeping the whole pattern would let
# its own | or ; end the command early.
strip_quoted() {
  printf '%s\n' "$command" | awk -v drop_dq="$1" -v keep_esc="$2" '
function regex_char(ch) {
  if (rb) { if (ch ~ /[A-Za-z]/) out = out "\\" ch; rb = 0 }
  else if (ch == "\\") rb = 1
}
{
  out = ""; sq = 0; esc = 0; rb = 0; n = length($0)
  for (i = 1; i <= n; i++) {
    c = substr($0, i, 1)
    if (sq) {
      if (c == "\047") { sq = 0; rb = 0; out = out "\047\047" }
      else if (keep_esc) regex_char(c)
      continue
    }
    if (esc) {
      if (!(drop_dq && dq)) out = out c
      else if (keep_esc) { if (!index("\\$`\"", c)) regex_char("\\"); regex_char(c) }
      esc = 0; continue
    }
    if (c == "\\") { if (!(drop_dq && dq)) out = out c; esc = 1; continue }
    if (c == "\"") { dq = !dq; rb = 0; out = out c; continue }
    if (c == "$" && substr($0, i + 1, 1) == "(") {
      depth++; outer[depth] = dq; parens[depth] = 1; dq = 0; rb = 0
      out = out "$("; i++; continue
    }
    if (dq) {
      if (!drop_dq) out = out c
      else if (keep_esc) regex_char(c)
      continue
    }
    if (c == "\047") { sq = 1; continue }
    if (depth && c == "(") parens[depth]++
    if (depth && c == ")" && --parens[depth] == 0) { dq = outer[depth]; depth-- }
    out = out c
  }
  if (sq) out = out "\047\047"
  print out
}' 2>/dev/null
}
unquoted=$(strip_quoted 0) || unquoted="$command"
[[ -n "$unquoted" ]] || unquoted="$command"
unexpanded=$(strip_quoted 1) || unexpanded="$unquoted"
[[ -n "$unexpanded" ]] || unexpanded="$unquoted"

add_warning() {
  if [[ -n "$warnings" ]]; then
    warnings="$warnings
$1"
  else
    warnings="$1"
  fi
}

if [[ "$command" =~ (^|[[:space:]\;])for[[:space:]]+[A-Za-z_][A-Za-z0-9_]*[[:space:]]+in[[:space:]]+\$\{?[A-Za-z_][A-Za-z0-9_]*\}?([[:space:]]|\;|$) ]]; then
  add_warning "zsh does not word-split unquoted variables: 'for x in \$VAR' iterates ONCE over the whole string and reports a clean zero rather than failing. Use an array -- list=(a b c); for x in \"\${list[@]}\" -- or 'while IFS= read -r'."
fi

# WHY: a spelled-out --replace is presumably deliberate. The search stops at the
# next | ; & or newline so `rg x | sort -rn` stays quiet; missing a pattern that
# contains one of those before the flag is the cheaper error for a warning.
rg_replace_re='(^|[[:space:]|;&(])rg[[:space:]]([^|;&'$'\n'']*[[:space:]])?-[A-Za-qs-z]*r[A-Za-z]*([[:space:]|;&)]|$)'
if [[ ! "$command" =~ --replace ]]; then
  if [[ "$unquoted" =~ $rg_replace_re ]]; then
    add_warning "rg -r is --replace, not recursive. ripgrep is already recursive; -r rewrites every match so the output reads like real hits and is not. The line-number flag is -n alone."
  fi
fi

# WHY: deliberately narrow. It fires only when one command both defines a
# multi-word quoted loop item and uses that variable unquoted, the shape that
# produced four false CI failures on 2026-07-31; a general "unquoted variable as
# argv" rule would be pure noise.
if [[ "$command" =~ for[[:space:]]+([A-Za-z_][A-Za-z0-9_]*)[[:space:]]+in[[:space:]]+\"[^\"]*[[:space:]][^\"]*\" ]]; then
  loop_var="${BASH_REMATCH[1]}"
  if [[ "$command" =~ [[:space:]]\$\{?"$loop_var"\}?([[:space:]]|\;|$) ]]; then
    add_warning "The loop item is a multi-word string, and \$$loop_var is used unquoted. zsh passes it as ONE argument, so a command like 'python3 \$$loop_var' tries to exec a file whose name contains spaces. Pass argv instead: run() { \"\$@\"; }."
  fi
fi

include_glob_re='(^|[[:space:]])--(include|exclude|exclude-dir)=[^[:space:]"\\]*[*?[]'
if [[ "$unexpanded" =~ $include_glob_re ]]; then
  add_warning "zsh expands an unquoted --include=*.ts as a filename glob before grep runs. With no match it prints 'no matches found' and skips that whole command while the rest of a ; chain still runs, so the output looks complete; 2>/dev/null and || true do not catch it. Quote the glob: --include='*.ts', or use rg -g '*.ts'."
fi

colon_modifier_re='(^|[^\\$])\$[A-Za-z_][A-Za-z0-9_]*:[a-zAPQ]'
if [[ "$unquoted" =~ $colon_modifier_re ]]; then
  add_warning "In zsh, \$name: followed by a letter applies a modifier instead of a separator: git show \$rev:tests/a.py asks for <rev>ests/a.py, and :h, :s, :l, :e, :c and :a rewrite the value too. Brace the name: \"\${rev}:tests/a.py\"."
fi

if [[ "$command" =~ (^|[[:space:]\;])(path|cdpath|fpath|manpath)= ]]; then
  add_warning "In zsh, 'path' (and cdpath/fpath/manpath) is tied to PATH. Assigning it masks command lookup for the rest of the shell. Use a task-specific name."
fi

# WHY: macOS only. Checked there on Apple and Homebrew git: basic regexes and -P
# take these escapes and -E does not. Other platforms link other regex
# libraries, so the warning stays quiet where it was not checked.
if [[ "$OSTYPE" == darwin* && "$command" == *git*grep*\\* ]]; then
  escapes=$(strip_quoted 1 1) || escapes=""
  segment='[^|;&'$'\n'']*'
  git_grep_class_re='(^|[[:space:]|;&(])git[[:space:]]('"$segment"'[[:space:]])?grep[[:space:]]('"$segment"'[[:space:]])?(-[A-Za-z]*E[A-Za-z]*|--extended-regexp)[[:space:]]'"$segment"'\\[sSwWdDbB]'
  if [[ "$escapes" =~ $git_grep_class_re ]]; then
    add_warning "On macOS, git grep -E does not know \\s, \\w, \\d or \\b: it accepts the pattern and matches nothing, and inside an alternation only that branch goes missing, so the output still looks complete. Use POSIX classes ([[:space:]], [[:alnum:]_], [[:digit:]]) and -w for whole words, or replace -E with -P."
  fi
fi

[[ -n "$warnings" ]] || exit 0

jq -n --arg ctx "Shell safety warning (not blocking):
$warnings" '{
  hookSpecificOutput: {
    hookEventName: "PreToolUse",
    additionalContext: $ctx
  }
}' 2>/dev/null || exit 0

exit 0
