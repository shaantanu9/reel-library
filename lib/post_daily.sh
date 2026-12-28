#!/bin/bash
# Post today's videos for the channels named, through post_youtube.py. launchd runs it once a day.
#   post_daily.sh myind shodkk            post now (public, each channel's daily_cap)
#   post_daily.sh --plan myind shodkk     show what would go up; nothing is sent
#   post_daily.sh --install 18 myind shodkk   run it every day at 18:00 from a separate copy of this repo
#   post_daily.sh --remove                stop the daily run
# It runs from its own clone because launchd may not read ~/Documents.
set -u
N=ai.myind.reel-library-youtube; HOME_DIR=$HOME/.local/share/yt-upload; COPY=$HOME_DIR/reel-library-daily; LOG=$HOME_DIR/reel-library-daily.log
PLIST=$HOME/Library/LaunchAgents/$N.plist; HERE=$(cd "$(dirname "$0")/.." && pwd)
case "${1:-}" in
  --plan) shift; cd "$HERE" || exit 1; for c in "$@"; do echo "== $c"; python3 lib/post_youtube.py --channel "$c"; done; exit;;
  --remove) launchctl bootout "gui/$(id -u)/$N" 2>/dev/null; rm -f "$PLIST"; echo "The daily run is off."; exit;;
  --install) hour=$2; shift 2; [ $# -gt 0 ] || { echo "name at least one channel"; exit 1; }
    [ -d "$COPY/.git" ] || git clone -q "$(git -C "$HERE" remote get-url origin)" "$COPY" || exit 1
    args=""; for c in "$@"; do args="$args<string>$c</string>"; done
    cat > "$PLIST" <<X
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>Label</key><string>$N</string>
<key>ProgramArguments</key><array><string>/bin/bash</string><string>$COPY/lib/post_daily.sh</string>$args</array>
<key>EnvironmentVariables</key><dict><key>PATH</key><string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string></dict>
<key>StartCalendarInterval</key><dict><key>Hour</key><integer>$hour</integer><key>Minute</key><integer>0</integer></dict>
<key>StandardOutPath</key><string>$LOG</string><key>StandardErrorPath</key><string>$LOG</string></dict></plist>
X
    launchctl bootout "gui/$(id -u)/$N" 2>/dev/null; launchctl bootstrap "gui/$(id -u)" "$PLIST" && echo "Every day at $hour:00: $*. Log: $LOG"; exit;;
esac
cd "$HERE" || exit 1
echo "== $(date '+%F %T')"; git pull --rebase -q || { echo "could not get the newest library; nothing posted"; exit 1; }
bad=0
for c in "$@"; do echo "-- $c"; out=$(python3 lib/post_youtube.py --channel "$c" --go --synthetic true --privacy public 2>&1) || bad=1; echo "$out"; case "$out" in *FAILED*) bad=1;; esac; done
[ $bad = 0 ] || osascript -e 'display notification "Look at reel-library-daily.log" with title "A YouTube post failed"' 2>/dev/null
exit $bad
