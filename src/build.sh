#!/bin/bash
# Build Limpie Foot: assets -> ROM -> HTML
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$ROOT/work"; R="$ROOT/release"; S="$ROOT/src"
mkdir -p "$W" "$R"
[ -f "$W/welcome.wav" ] || espeak-ng -v en-us+m3 -s 125 -p 35 -g 2 -w "$W/welcome.wav" "Welcome to Bar-camp-sted, Connecticut!"
[ -f "$W/winner.wav" ] || espeak-ng -v en-us+m3 -s 120 -p 35 -w "$W/winner.wav" "Winner is you!"
python3 "$S/gen_assets.py"
DMC=$(cat "$W/dmc_size.txt")
DMCSTART=$(( (0xFFFA - DMC) & ~63 ))
DMCSIZE=$(( 0xFFFA - DMCSTART ))
PRGSIZE=$(( DMCSTART - 0xC000 ))
sed -e "s/@PRGSIZE@/$PRGSIZE/; s/@DMCSTART@/$DMCSTART/; s/@DMCSIZE@/$DMCSIZE/" "$S/nes.cfg.in" > "$W/nes.cfg"
cd "$W"
cc65 -Ors -Cl -t nes -I "$S" -I "$W" "$S/main.c" -o main.s
ca65 main.s -o main.o
ca65 "$S/crt0.s" -o crt0.o
ca65 "$S/sound.s" -o sound.o
ca65 assets.s -o assets.o -I "$W"
ld65 -C nes.cfg -o "$R/limpie_foot.nes" crt0.o main.o sound.o assets.o nes.lib -m map.txt -Ln labels.txt
python3 "$S/make_html.py"
sha256sum "$R/limpie_foot.nes"
