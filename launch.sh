#!/bin/bash
set -e

cd -- "$(dirname -- "$0")"
./rer_a_horaire.sh

# Serve only the display, assets, and generated schedule.
public=$(mktemp -d)
cleanup() {
    for name in display.html assets output_appli_rer_a.txt; do
        if [ -L "$public/$name" ]; then
            unlink -- "$public/$name"
        fi
    done
    rmdir -- "$public"
}
trap cleanup EXIT
ln -s -- "$PWD/display.html" "$PWD/assets" "$PWD/output_appli_rer_a.txt" "$public/"
python3 -m http.server 8001 --bind 127.0.0.1 --directory "$public"
