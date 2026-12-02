import json, pathlib, re
root=pathlib.Path(r'src/dqi/qv2_m4/kit/repo/runs')
rows=[]
for p in root.rglob('*'):
 if not p.is_file() or p.suffix.lower() not in {'.json','.md','.txt','.log'}: continue
 s=p.read_text(encoding='utf-8',errors='ignore')
 if not any(k in s.lower() for k in ['qv2','dqi','toffoli','cost','score']): continue
 hits=[]
 for pat in [r'(?i)(?:score|cost|bill|toffoli|mean[_ ]?t|q2t|q\^2t)[^\n]{0,100}',r'(?i)\b\d{3}(?:[,.]\d{3})+(?:\.\d+)?\s*[bBtT]?']:
  hits += re.findall(pat,s)
 rows.append((p.stat().st_mtime,p.relative_to(root),p.stat().st_size,' | '.join(hits[:10])))
for row in sorted(rows,reverse=True)[:260]: print(f'{row[0]:.0f}\t{row[1]}\t{row[2]}\t{row[3][:600]}')
