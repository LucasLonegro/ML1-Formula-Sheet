#!/bin/sh
# Rebuild the extension with up-to-date indexes. Run from ext/. Needs the main sheet built (../main.pdf, ../main.aux).
set -e
cd "$(dirname "$0")"
python3 tools/sheet_index.py          # x_sheetindex.tex, x_sheetpages.tex (sheet problems + D pages)
python3 tools/sheet_pointers.py       # page numbers inside \sheet{...} pointers (edits x?.tex in place)
[ -f x_subject.tex ] || echo '% placeholder' > x_subject.tex
latexmk -pdf ext_main.tex >/dev/null  # pages of extension blocks and rows
python3 tools/subject_index.py        # x_subject.tex
python3 tools/ext_rowpointers.py      # pages inside \xrow{...} pointers
latexmk -pdf ext_main.tex >/dev/null
python3 tools/ext_rowpointers.py      # again, after reflow
python3 tools/subject_index.py
latexmk -pdf ext_main.tex
