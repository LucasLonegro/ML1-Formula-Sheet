# Rewrite \sheet{...} pointers in ext/x?.tex: uniform names (PCx.y, mock I.3) and page numbers in the main sheet.
# Idempotent: previously added page tags " \shp{...}" are removed first. Run after building main.pdf.
import re, json, pathlib, sys, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import sheet_rows as SR
here = pathlib.Path(__file__).resolve().parent; root = here.parents[1]
aux = (root/'main.aux').read_text(errors='ignore')
lab = {m.group(1): m.group(2) for m in re.finditer(r'\\newlabel\{([^}]*)\}\{\{[^}]*\}\{([^}]*)\}', aux)}
rows = json.loads(subprocess.run([sys.executable, str(here/'sheet_rows.py')] + [str(root/f'l{i}.tex') for i in range(1,8)] + ['--pdf', str(root/'main.pdf')], capture_output=True, text=True).stdout)
key = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
lec_first = {}
for m in re.finditer(r'\\contentsline \{chapter\}\{.*?(L\d)[^}]*\}\{(\d+)\}', (root/'main.toc').read_text()):
    lec_first.setdefault(m.group(1).lower(), m.group(2))
def pages_for(c):
    pg = []
    for m in re.finditer(r'PC(\d)\.(\d)', c):
        p = lab.get(f'pc:{m.group(1)}.{m.group(2)}'); p and pg.append(p)
    for m in re.finditer(r'mock (I{1,3})(?:\.(\d+))?', c):
        part, sub = m.group(1), m.group(2)
        p = lab.get(f'ex:{part}.{sub}') if part == 'III' and sub else lab.get(f'ex:{part}')
        p and pg.append(p)
    for m in re.finditer(r'\b[lL]([1-7])[ab]?\b', c):
        f = f'l{m.group(1)}.tex'; seg = key(SR.strip_tex(c[m.end():])) + key(c[m.end():])
        first = key(SR.strip_tex(re.split(r',', c[m.end():])[0].replace('row', '', 1)))
        hits = [r['page'] for r in rows if r['file'] == f and r['page'] and len(key(r['name'])) >= 5 and (key(r['name'])[:14] in seg or (len(first) >= 6 and key(r['name']).startswith(first[:20])))]
        pg += [str(h) for h in hits] or [lec_first.get(f'l{m.group(1)}', '') + 'ff']
    for m in re.finditer(r'\bD(\d+)\b', c):
        for k, v in re.findall(r'\\newlabel\{(d:[^}]*)\}\{\{D(\d+)\}', aux):
            if v == m.group(1): pg.append(lab[k])
    pg = sorted({p for p in pg if p and p != 'ff'}, key=lambda x: int(x.rstrip('f')))
    return pg
def norm(c):
    c = re.sub(r'\s*\\shp\{[^}]*\}', '', c)
    c = re.sub(r'appx\d?\s+(?:exam|Exam|mock)\s+', 'mock ', c); c = re.sub(r'appx3\s+', 'mock ', c)
    c = re.sub(r'appx\d?\s+(PC)', r'\1', c); c = re.sub(r'\bExam (I)', r'mock \1', c)
    return c
def fix(m):
    c = norm(m.group(1)); pg = pages_for(c)
    return '\\sheet{' + c + ((' \\shp{' + ','.join(pg) + '}') if pg else '') + '}'
n = 0
for f in sorted((root/'ext').glob('x[0-7].tex')):
    s = f.read_text()
    s2 = re.sub(r'\\sheet\{((?:[^{}]|\{[^{}]*\})*)\}', fix, s)
    n += sum(1 for _ in re.finditer(r'\\shp\{', s2)); f.write_text(s2)
print('pointers with pages:', n)
