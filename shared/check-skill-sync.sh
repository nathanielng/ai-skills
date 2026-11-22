#!/usr/bin/env bash
# Check that skills present in both kiro-skills/ and claude-skills/ stay aligned.
#
# For each shared skill:
#   - every file except SKILL.md must be byte-identical
#   - SKILL.md must be identical after normalizing the script invocation line
#       python3 ~/.kiro/skills/<skill>/<script>            (Kiro)
#       $PYTHON "$CLAUDE_SKILLS_DIR/<skill>/<script>"      (Claude)
#
# Default: the skills listed in shared/aligned-skills.txt.
#
# Usage: shared/check-skill-sync.sh [--installed] [--all] [skill ...]
#   --installed   also compare ~/.kiro/skills and ~/.claude/skills to the repo
#   --all         check every skill present in both kiro-skills/ and claude-skills/
# Exit status is non-zero if anything differs.

set -u
repo="$(cd "$(dirname "$0")/.." && pwd)"
installed=0; all=0
while [ $# -gt 0 ]; do
  case "$1" in
    --installed) installed=1; shift ;;
    --all) all=1; shift ;;
    *) break ;;
  esac
done

if [ $# -gt 0 ]; then
  skills=("$@")
elif [ "$all" = 1 ]; then
  skills=($(comm -12 <(ls "$repo/kiro-skills") <(ls "$repo/claude-skills")))
else
  skills=($(grep -v '^#' "$repo/shared/aligned-skills.txt"))
fi

normalize() {
  perl -pe 's{\$PYTHON "\$CLAUDE_SKILLS_DIR/([^"]+)"}{RUN $1}g; s{python3 ~/\.kiro/skills/(\S+)}{RUN $1}g' "$1"
}

fail=0
report() { echo "DIFF  $1"; fail=1; }

for s in "${skills[@]}"; do
  k="$repo/kiro-skills/$s"; c="$repo/claude-skills/$s"
  [ -d "$k" ] && [ -d "$c" ] || { echo "SKIP  $s (not in both)"; continue; }

  # Non-SKILL.md files must be identical
  out=$(diff -rq -x SKILL.md -x __pycache__ -x .DS_Store "$k" "$c") || { report "$s: $out"; }

  # SKILL.md identical after normalization
  if ! diff -q <(normalize "$k/SKILL.md") <(normalize "$c/SKILL.md") >/dev/null; then
    report "$s/SKILL.md (kiro vs claude)"
    diff <(normalize "$k/SKILL.md") <(normalize "$c/SKILL.md") | sed 's/^/        /' | head -20
  fi

  if [ "$installed" = 1 ]; then
    diff -rq -x __pycache__ -x .DS_Store -x config.json "$k" "$HOME/.kiro/skills/$s" >/dev/null 2>&1 || report "$s: ~/.kiro/skills/$s differs from repo"
    diff -rq -x __pycache__ -x .DS_Store -x config.json "$c" "$HOME/.claude/skills/$s" >/dev/null 2>&1 || report "$s: ~/.claude/skills/$s differs from repo"
  fi
done

[ "$fail" = 0 ] && echo "OK: ${#skills[@]} skills checked, no drift"
exit "$fail"
