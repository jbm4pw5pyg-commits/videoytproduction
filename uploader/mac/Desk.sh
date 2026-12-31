#!/bin/bash
# macOS /bin/bash 3.2. No access to files outside the selected folder and the managed cache.
set -eu
umask 077
export PATH=/usr/bin:/bin:/usr/sbin:/sbin LC_ALL=C
app="$HOME/Library/Application Support/YouTubePaare"
desk="$HOME/Desktop"
lib="$HOME/Movies/YouTube"
mkdir -p "$app" "$lib"
[ -d "$desk" ] || exit 1
[ ! -L "$app" ] && [ ! -L "$lib" ] || exit 1
if ! mkdir "$app/busy" 2>/dev/null; then
    if [ -f "$app/busy/pid" ] && ! kill -0 "$(cat "$app/busy/pid")" 2>/dev/null; then
        rm -f "$app/busy/pid"; rmdir "$app/busy"; mkdir "$app/busy"
    else exit 0; fi
fi
echo $$ > "$app/busy/pid"
trap 'rm -f "$app/busy/pid"; rmdir "$app/busy"' EXIT
clear_links(){
    [ -f "$app/links" ] || return 0
    while IFS=$'\t' read -r file target; do
        [[ "$file" =~ ^[a-zA-Z0-9_-]+\.(jpg|mp4)$ ]] || continue
        [[ "$target" == "$lib/"* ]] || continue
        if [ -L "$desk/$file" ] && [ "$(readlink "$desk/$file")" = "$target" ]; then unlink "$desk/$file"; fi
    done < "$app/links"
    : > "$app/links"
}
if [ "${1:-}" = off ];then clear_links;exit 0;fi
root=$(cat "$app/folder")
[ -d "$root" ] || exit 0
valid(){
    [[ "${1##*/}" =~ ^20[0-9]{2}-[0-9]{2}-[0-9]{2}\ [0-9]{4}([0-9]{2})?$ ]] &&
    [ ! -L "$1" ] && [ -f "$1/Start.txt" ] && [ ! -L "$1/Start.txt" ] &&
    [ "$(cat "$1/Start.txt")" = YT-DESK-1 ]
}
newest=
for batch in "$root"/20??-??-??\ *;do if valid "$batch";then newest=$batch;fi;done
[ -n "$newest" ] || exit 0
stamp=${newest##*/}
last=$(cat "$app/date" 2>/dev/null || :)
[[ "$last" > "$stamp" ]] && exit 0
if [[ "$last" != "$stamp" ]];then
    clear_links
    printf '%s\n' "$stamp" > "$app/date.tmp"
    mv "$app/date.tmp" "$app/date"
fi
good(){
    [ -f "$1" ] && [ ! -L "$1" ] && [ "$(shasum -a 256 < "$1" | cut -d' ' -f1)" = "$2" ]
}
cache(){
    local file="$dst/$1" hash=$2 count=$3 part index source
    if [ -f "$file" ] && [ ! -L "$file" ] && [ -f "$dst/.$1.ok" ] && [ ! -L "$dst/.$1.ok" ] && [ "$(cat "$dst/.$1.ok")" = "$hash" ] && [ ! "$file" -nt "$dst/.$1.ok" ];then return 0;fi
    if [ -e "$file" ] || [ -L "$file" ];then good "$file" "$hash" || return 1
    else
        local tmp
        tmp=$(mktemp "$dst/.lokal.XXXXXX") || return 1
        for ((index=1;index<=count+1;index++));do
            source="$batch/$1"
            if [ "$count" != 0 ];then
                [ "$index" -le "$count" ] || break
                source=$(printf '%s.%03d' "$source" "$index")
            fi
            if ! { [ -f "$source" ] && [ ! -L "$source" ] && cat "$source" >> "$tmp"; }; then rm -f "$tmp";return 1;fi
        done
        if ! good "$tmp" "$hash";then rm -f "$tmp";return 1;fi
        mv -n "$tmp" "$file" || return 1
    fi
    [ ! -L "$dst/.$1.ok" ] || return 1
    echo "$hash" > "$dst/.$1.ok"
}
link_pair(){
    local base="$n" num=1 ext file ok
    if [ -f "$app/links" ] && grep -Fq -- "$dst/$n.mp4" "$app/links" && grep -Fq -- "$dst/$n.jpg" "$app/links";then
        row=$((row+1));return 0
    fi
    while :;do
        ok=yes
        for ext in mp4 jpg;do
            file="$desk/$base.$ext"
            if [ -L "$file" ] && [ "$(readlink "$file")" = "$dst/$n.$ext" ] && grep -Fqx -- "$base.$ext"$'\t'"$dst/$n.$ext" "$app/links" 2>/dev/null;then :
            elif [ -e "$file" ] || [ -L "$file" ];then ok=no;fi
        done
        [ "$ok" = yes ] && break
        num=$((num+1));base="$n-$num"
    done
    local changed=no
    for ext in mp4 jpg;do
        if [ ! -L "$desk/$base.$ext" ];then
            ln -s "$dst/$n.$ext" "$desk/$base.$ext"
            printf '%s\t%s\n' "$base.$ext" "$dst/$n.$ext" >> "$app/links"
            changed=yes
        fi
    done
    if [ "$changed" = yes ] && [ "$(uname)" = Darwin ];then
        osascript "$app/Position.scpt" "$base.mp4" "$base.jpg" "$row" </dev/null || echo 'Position im Finder nicht verfügbar.'
    fi
    row=$((row+1))
}
read_batch(){
    [ -f "$batch/Paare.tsv" ] && [ ! -L "$batch/Paare.tsv" ] || return 0
    dst="$lib/${batch##*/}"
    [ ! -L "$dst" ] || return 1
    mkdir -p "$dst"
    row=0
    while IFS=$'\t' read -r n v j count extra;do
        [[ "$n" =~ ^[A-Za-z0-9_][A-Za-z0-9_-]{0,35}$ && "$v" =~ ^[0-9a-f]{64}$ && "$j" =~ ^[0-9a-f]{64}$ && "$count" =~ ^(0|[1-9][0-9]{0,2})$ && -z "$extra" ]] || continue
        if cache "$n.mp4" "$v" "$count" && cache "$n.jpg" "$j" 0; then
            if [ "$batch" = "$newest" ];then link_pair;fi
        else echo "Datei fehlt oder Prüfsumme falsch, versuche es später erneut. $n";fi
    done < "$batch/Paare.tsv"
}
batch=$newest;read_batch
if [ "${1:-}" = archive ];then
    for batch in "$root"/20??-??-??\ *;do
        if valid "$batch" && [ "$batch" != "$newest" ];then read_batch;fi
    done
fi
