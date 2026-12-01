#!/bin/sh
# Ink width of a string in em (glyph units / size) for the lid logo font.
# Renders at size 100 to SVG and takes the x extent of the outline.
# usage: tools/text_width.sh 0V3RR1D3
set -e
cd "$(dirname "$0")/../src"
t=$(mktemp -d)
printf 'use <../fonts/Orbitron-Black.ttf>\ntext("%s", size=100, font="Orbitron:style=Black");\n' "$1" > _text_width.scad
openscad -o "$t/w.svg" _text_width.scad 2>/dev/null; rm -f _text_width.scad
python3 -c "import re,sys; d=re.search(r'd=\"([^\"]*)\"', open(sys.argv[1]).read()).group(1); x=[float(a) for a in re.findall(r'(-?[0-9.]+),', d)]; print(round((max(x)-min(x))/100, 4))" "$t/w.svg"
rm -rf "$t"
