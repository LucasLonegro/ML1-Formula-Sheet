# latexmk configuration -------------------------------------------------
# The book is built from main.tex. Without this, running `latexmk` with no
# argument makes it try to typeset every .tex fragment in the folder
# (l1.tex, deriv2.tex, eb_preamble.tex, ...) and fail.
@default_files = ('main.tex');
$pdf_mode = 1;              # pdflatex
$interaction = 'nonstopmode';
