# Add/refresh page numbers in \xrow{Row name} pointers of ext/x?.tex (pages of the extension's own concept rows).
# Idempotent: an existing " \shp{..}" inside \xrow{...} is replaced. Run after a build of ext_main.pdf.
import re, pathlib, sys
here = pathlib.Path(__file__).resolve().parent; ext = here.parent
sys.path.insert(0, str(here)); import sheet_rows as SR
P = SR.pages(str(ext/'ext_main.pdf'))
rows = []; last = 0
R = SR.ext_ranges(str(ext/'ext_main.toc'))
for i in range(8):
    f = ext/f'x{i}.tex'; lo, hi = R[i] if i < len(R) else (0, len(P))
    for raw, name in SR.rows(str(f)):
        k = SR.key(name)[:18]; pg = None
        if len(k) >= 4:
            j = SR.find_page(P, k, last, lo, hi)
            if j is None and len(SR.math_key(raw)) >= 8: j = SR.find_page(P, SR.math_key(raw), last, lo, hi)
            if j is not None: pg = j+1
        if pg and not raw.startswith('GROUP '): last = pg-1   # groups are listed before the rows of their block
        rows.append((f.name, SR.key(name), pg))
miss = []
for i in range(8):
    f = ext/f'x{i}.tex'; s = f.read_text()
    def fix(m):
        name = re.sub(r'\s*\\shp\{[^}]*\}', '', m.group(1)); k = SR.key(SR.strip_tex(name))
        cand = [r for r in rows if r[2] and (r[1].startswith(k[:16]) or k.startswith(r[1][:16])) and len(k) >= 3]
        cand.sort(key=lambda r: (r[0] != f.name,))
        if not cand: miss.append((f.name, name)); return '\\xrow{' + name + '}'
        return '\\xrow{' + name + ' \\shp{' + str(cand[0][2]) + '}}'
    f.write_text(re.sub(r'\\xrow\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}', fix, s))
print('unresolved:', miss)
