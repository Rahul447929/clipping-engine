#!/bin/zsh
# Install (or remove) the agents' launchd schedule for the current user.
#
#   agents/install_schedule.sh          # scraper 07:00, Eyes (the clipping agent) 07:30 and 14:00
#   agents/install_schedule.sh remove   # take the schedule off again
#
# launchd runs a job missed while the Mac slept when it wakes, but not while it
# is shut down. To wake the Mac for the morning run:  sudo pmset repeat wakeorpoweron MTWRFSU 06:55:00

set -euo pipefail
repo="${0:A:h:h}"
target="$HOME/Library/LaunchAgents"
domain="gui/$(id -u)"

for name in scraper eyes; do
  label="com.clippingengine.$name"
  plist="$target/$label.plist"
  launchctl bootout "$domain/$label" 2>/dev/null || true
  if [[ "${1:-}" == "remove" ]]; then
    rm -f "$plist"
    print "removed $label"
    continue
  fi
  mkdir -p "$target" "$repo/data/logs"
  sed "s#__REPO__#$repo#g" "$repo/agents/launchd/$label.plist" > "$plist"
  plutil -lint "$plist" >/dev/null
  launchctl bootstrap "$domain" "$plist"
  print "installed $label"
done
