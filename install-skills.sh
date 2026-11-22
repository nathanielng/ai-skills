#!/usr/bin/env bash
# Install the aligned skills (shared/aligned-skills.txt) as real copies into
# ~/.kiro/skills and ~/.claude/skills. Symlinks at the target are replaced.
#
# Usage: ./install-skills.sh [--dry-run] [--kiro-only|--claude-only] [skill ...]

set -eu
repo="$(cd "$(dirname "$0")" && pwd)"
dry=0; do_kiro=1; do_claude=1
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) dry=1; shift ;;
    --kiro-only) do_claude=0; shift ;;
    --claude-only) do_kiro=0; shift ;;
    *) break ;;
  esac
done

if [ $# -gt 0 ]; then skills=("$@"); else skills=($(grep -v '^#' "$repo/shared/aligned-skills.txt")); fi

run() { if [ "$dry" = 1 ]; then echo "  [dry-run] $*"; else "$@"; fi; }

install_one() {  # <src_dir> <dest_dir>
  local src="$1" dest="$2"
  [ -d "$src" ] || { echo "  missing source: $src" >&2; return 1; }
  if [ -L "$dest" ]; then echo "  replacing symlink $dest"; run rm "$dest"; fi
  run mkdir -p "$dest"
  run rsync -a --delete --exclude __pycache__ --exclude .DS_Store --exclude config.json "$src/" "$dest/"
  echo "  installed $dest"
}

for s in "${skills[@]}"; do
  echo "$s"
  [ "$do_kiro" = 1 ] && install_one "$repo/kiro-skills/$s" "$HOME/.kiro/skills/$s"
  [ "$do_claude" = 1 ] && install_one "$repo/claude-skills/$s" "$HOME/.claude/skills/$s"
done

[ "$dry" = 1 ] && exit 0
"$repo/shared/check-skill-sync.sh" --installed
