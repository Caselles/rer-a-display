#!/bin/bash
set -e

cd -- "$(dirname -- "$0")"

output=$(mktemp .rer-a.XXXXXX)
trap 'rm -f -- "$output"' EXIT

{
    echo "Last run at Paris time: $(TZ=Europe/Paris date '+%Y-%m-%d %H:%M:%S')"
    echo "--------------------------------------------------"
    python3 script.py
} > "$output"

mv -- "$output" output_appli_rer_a.txt
