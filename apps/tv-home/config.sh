#!/bin/sh
# Saves the launcher config outside the app (survives reinstalls).
# Usage: config.sh save <base64 JSON>   (called via hbchannel exec)
# Prints "saved" once the new file is in place (TV Home checks for it). Each
# save writes its own temp file, so two saves at once never mix.
DATA=/var/lib/webosbrew/atvhome
mkdir -p "$DATA/wallpapers"
case "$1" in
save)
    tmp="$DATA/config.json.$$.tmp"
    if echo "$2" | base64 -d > "$tmp" && [ -s "$tmp" ] && mv "$tmp" "$DATA/config.json"; then
        echo saved
    else
        rm -f "$tmp"; echo "config not saved" >&2; exit 1
    fi
    ;;
*)
    echo "usage: $0 save <base64>" >&2; exit 2 ;;
esac
