#!/bin/bash
set -eu
app="$HOME/Library/Application Support/YouTubePaare"
label=local.youtube.paare
launchctl bootout "gui/$UID/$label" 2>/dev/null || true
if [ -f "$app/Desk.sh" ];then /bin/bash "$app/Desk.sh" off;fi
if [ -f "$HOME/Library/LaunchAgents/$label.plist" ];then unlink "$HOME/Library/LaunchAgents/$label.plist";fi
echo 'Automatik ausgeschaltet. Deine Filme und Bilder bleiben erhalten.'
