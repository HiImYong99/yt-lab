#!/bin/sh
# yt-lab pre-push: a push to main that touches a notices feed must leave every
# football notice with a decision for every sibling app (follow.py check).
# Installed as .git/hooks/pre-push by install-hook.sh.
zero=0000000000000000000000000000000000000000
top=$(git rev-parse --show-toplevel)
tool="$top/_tools/sibling-follow/follow.py"
status=0
while read -r lref lsha rref rsha; do
  [ "$lsha" = "$zero" ] && continue
  [ "$rref" = refs/heads/main ] || continue
  git cat-file -e "$lsha:_tools/sibling-follow/follow.py" 2>/dev/null || continue
  [ -f "$tool" ] || continue
  if [ "$rsha" != "$zero" ] && git cat-file -e "$rsha" 2>/dev/null &&
    git diff --quiet "$rsha" "$lsha" -- '*-notices.json' '_tools/sibling-follow'; then
    continue
  fi
  SIBLING_FOLLOW_REF="$lsha" python3 "$tool" check || status=1
done
exit $status
