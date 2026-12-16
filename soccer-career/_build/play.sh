#!/bin/bash
# Build the app's browser trial (WEB_TRIAL) and copy it to soccer-career/play/.
#   soccer-career/_build/play.sh ~/worktrees/soccer-career/web-trial
# The app must contain lib/web_trial.dart; build from the tag the stores serve,
# in a worktree of its own (trial_slim.py edits files there while it builds).
# CanvasKit is left out: Flutter loads it from gstatic. Server calls go to
# .invalid, so the trial behaves like airplane mode.
# PYTHON must have fonttools and Pillow.
set -euo pipefail
APP="$(cd "${1:?path to the soccer-career app checkout}" && pwd)"
SITE="$(cd "$(dirname "$0")/.." && pwd)"
PYTHON="${PYTHON:-python3}"
SLIM="$SITE/_build/trial_slim.py"
test -f "$APP/lib/web_trial.dart"
"$PYTHON" -c 'import fontTools, PIL'
trap '"$PYTHON" "$SLIM" restore "$APP"' EXIT
"$PYTHON" "$SLIM" patch "$APP"
(cd "$APP" && flutter build web --release \
  --dart-define=WEB_TRIAL=true --dart-define=QA_BASE=https://offline.invalid \
  --base-href /soccer-career/play/)
rsync -a --delete --exclude canvaskit/ --exclude vercel.json --exclude .last_build_id \
  "$APP/build/web/" "$SITE/play/"
"$PYTHON" "$SLIM" finish "$APP" "$SITE/play"
cp "$SITE/_build/play.html" "$SITE/play/index.html"
du -sh "$SITE/play"
