# Find the page of every concept-table row of a LaTeX book (main sheet or extension) by searching its PDF text.
# Usage: python3 sheet_rows.py <tex files...> --pdf <pdf>  -> prints TSV: file, row name, page
import re, sys, subprocess, json, unicodedata
def strip_tex(s):
    s = re.sub(r'\\(dl|src|X|D|sD|sheet|lk|pc)\{[^{}]*(\{[^{}]*\}[^{}]*)*\}', '', s)
    s = re.sub(r'\$[^$]*\$', ' ', s)
    s = re.sub(r'\\[a-zA-Z]+\*?', ' ', s); s = re.sub(r'[{}~]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()
def key(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).lower())
def math_key(raw):
    # fallback search key that keeps math content (e.g. 'Depth-$k$ trees' -> 'depthktrees'); annotations dropped
    raw = re.sub(r'\\(dl|src)\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}', '', raw)
    return key(re.sub(r'\\[a-zA-Z]+\*?', '', raw))[:12]
def find_page(P, k, last, lo=0, hi=None):
    # first page index (0-based) whose text contains k, searching [last, hi) then [lo, last); None if absent
    hi = len(P) if hi is None else hi; st = min(max(last, lo), hi)
    for i in list(range(st, hi)) + list(range(lo, st)):
        if k in P[i]: return i
    return None
def ext_ranges(toc):
    # 0-based page index ranges [lo, hi) of the extension's chapters E0..E7, from chapter start up to (not incl.) its Question finder page.
    # Keeps a row lookup from matching the row's own name in a question finder or in the subject index.
    starts, finders = [], []
    for m in re.finditer(r'\\contentsline \{(chapter|section)\}\{(.*)\}\{(\d+)\}\{[^}]*\}', open(toc).read()):
        if m.group(1) == 'chapter' and re.search(r'\bE\d', m.group(2)): starts.append(int(m.group(3)))
        elif m.group(1) == 'section' and 'Question finder' in m.group(2) and len(finders) < len(starts): finders.append(int(m.group(3)))
    return [(a-1, max(a, b-1)) for a, b in zip(starts, finders)]
def rows(tex):
    s = open(tex).read(); out = []
    for blk in re.findall(r'\\begin\{tabularx\}.*?\\end\{tabularx\}', s, flags=re.S):
        blk = re.sub(r'\\cthead', '', blk)
        for g in re.findall(r'\\grp\{((?:[^{}]|\{[^{}]*\})*)\}', blk):
            out.append(('GROUP ' + g, strip_tex(g)))
        for cell in re.split(r'\\\\', blk):
            cell = re.sub(r'^\s*(\\begin\{tabularx\}\{[^}]*\}\{[^}]*\})', '', cell)
            lines = [l for l in cell.strip().split('\n') if l.strip() and not re.match(r'\s*\\(grp|story|bottomrule|midrule|toprule|end\{tabularx|figrow|noalign|addlinespace)', l)]
            if not lines: continue
            first = '\n'.join(lines).split('&')[0]
            raw = first.strip(); name = strip_tex(raw)
            if name: out.append((raw, name))
    return out
def pages(pdf):
    n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
    return [key(subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), pdf, '-'], capture_output=True, text=True).stdout) for p in range(1, n+1)]
if __name__ == '__main__':
    a = sys.argv[1:]; pdf = a[a.index('--pdf')+1]; texs = a[:a.index('--pdf')]
    P = pages(pdf); res = []; last = 0
    for t in texs:
        for raw, name in rows(t):
            k = key(name)[:18]; pg = None
            if len(k) >= 4:
                for i in list(range(last, len(P))) + list(range(0, last)):
                    if k in P[i]: pg = i+1; break
            if pg: last = pg-1
            res.append({'file': t.split('/')[-1], 'name': name, 'raw': raw, 'page': pg})
    print(json.dumps(res, ensure_ascii=False, indent=0))
