#!/bin/sh
# Points yt-lab's shared pre-push hook (all worktrees) at pre-push.sh.
set -e
hooks=$(git rev-parse --git-common-dir)/hooks
cat > "$hooks/pre-push" <<'EOF'
#!/bin/sh
f="$(git rev-parse --show-toplevel)/_tools/sibling-follow/pre-push.sh"
[ -f "$f" ] && exec sh "$f" "$@"
exit 0
EOF
chmod +x "$hooks/pre-push"
echo "installed $hooks/pre-push"
