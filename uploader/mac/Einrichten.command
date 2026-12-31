#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")"
app="$HOME/Library/Application Support/YouTubePaare"
label=local.youtube.paare
plist="$HOME/Library/LaunchAgents/$label.plist"
folder=$(osascript -e 'POSIX path of (choose folder with prompt "Wähle den Ordner YouTube in Google Drive. Lass den Ordner anschließend in Drive verfügbar.")')
folder=${folder%/}
if [ "${folder##*/}" != 'YouTube' ] || [ ! -d "$folder" ];then echo "Bitte den YouTube-Ordner wählen.";exit 1;fi
mkdir -p "$app" "$HOME/Library/LaunchAgents"
launchctl bootout "gui/$UID/$label" 2>/dev/null || true
cp Desk.sh Position.scpt "$app/"
chmod 700 "$app/Desk.sh"
printf '%s\n' "$folder" > "$app/folder"
if [ -e "$app/service.plist" ];then unlink "$app/service.plist";fi
plutil -create xml1 "$app/service.plist"
plutil -insert Label -string "$label" "$app/service.plist"
plutil -insert ProgramArguments -array "$app/service.plist"
plutil -insert ProgramArguments.0 -string /bin/bash "$app/service.plist"
plutil -insert ProgramArguments.1 -string "$app/Desk.sh" "$app/service.plist"
plutil -insert RunAtLoad -bool YES "$app/service.plist"
plutil -insert StartInterval -integer 45 "$app/service.plist"
plutil -insert StandardErrorPath -string "$app/Hinweise.log" "$app/service.plist"
plutil -insert StandardOutPath -string "$app/Hinweise.log" "$app/service.plist"
plutil -lint "$app/service.plist"
mv "$app/service.plist" "$plist"
echo "Der erste Abgleich kann einige Minuten dauern. Zugriff auf Schreibtisch und Finder zulassen."
/bin/bash "$app/Desk.sh" archive
launchctl bootstrap "gui/$UID" "$plist"
echo "Aktiv. Die Dateien stehen in Filme/YouTube. Nur die verwalteten Verknüpfungen wechseln."
