import pymupdf as fitz, json, sys, re
def stream(path, p0, p1):
    d = fitz.open(path); out = []
    for pn in range(p0-1, p1):
        pg = d[pn]; W = pg.rect.width; cols = [[], []]
        for b in pg.get_text("dict")["blocks"]:
            if b['type'] != 0: continue
            for l in b['lines']:
                t = ''.join(s['text'] for s in l['spans']).strip()
                if not t: continue
                s = l['spans'][0]; x0, y0 = l['bbox'][0], l['bbox'][1]
                cols[0 if x0 < W/2 - 5 else 1].append((y0, x0, s['font'], round(s['size']), t))
        for c in cols:
            for y, x, f, sz, t in sorted(c):
                if sz == 8 and re.fullmatch(r"\d+", t): continue
                out.append((pn+1, f, sz, t))
    return out
if __name__ == "__main__":
    s = stream(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    json.dump(s, open(sys.argv[4], "w"), ensure_ascii=False)
    print(len(s))
