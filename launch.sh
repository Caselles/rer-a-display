#!/bin/bash
set -e

cd -- "$(dirname -- "$0")"
./rer_a_horaire.sh

# Serve only the display, assets, and generated schedule.
public=$(mktemp -d)
refresh_pid=
cleanup() {
    if [ -n "$refresh_pid" ]; then
        kill "$refresh_pid" 2>/dev/null || true
        wait "$refresh_pid" 2>/dev/null || true
    fi
    for name in display.html assets output_appli_rer_a.txt; do
        if [ -L "$public/$name" ]; then
            unlink -- "$public/$name"
        fi
    done
    rmdir -- "$public"
}
trap cleanup EXIT
ln -s -- "$PWD/display.html" "$PWD/assets" "$PWD/output_appli_rer_a.txt" "$public/"
(
    while sleep 60; do
        if ! ./rer_a_horaire.sh; then
            echo "Schedule refresh failed. Retrying in 60 seconds." >&2
        fi
    done
) &
refresh_pid=$!
python3 -m http.server 8001 --bind 127.0.0.1 --directory "$public"
