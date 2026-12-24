import json, re, csv, pymupdf as pdf
from pathlib import Path
from collections import Counter
import os
os.chdir(Path(__file__).resolve().parent)
data=json.loads(Path('catalog.json').read_text())
rows=[]
errors=[]
total=size=0
for s,d in data.items():
 n='1'+s.replace('.','')
 folder=Path('TS_'+s)
 files=list(folder.glob('*.pdf'))
 versions=[]; links=[]
 for v in d['versions']:
  matches=[p for p in files if n+'v'+v.replace('.','') in p.name]
  if len(matches)!=1:
   errors.append((s,v,'missing'));continue
  p=matches[0]
  try:
   with pdf.open(p) as doc:
    assert doc.is_pdf and doc.page_count>0
    cover=''.join(doc[0].get_text().split()).lower()
    if ('ts'+n+'v'+'.'.join(str(int(x)) for x in v.split('.'))) not in cover:errors.append((s,v,cover[:130]))
   versions.append(v); links.append(f'<a href="{p.as_posix()}">{v}</a>')
   total+=1;size+=p.stat().st_size
  except Exception as e:errors.append((s,v,str(e)))
 status='Не найдено' if d['status']==404 else 'OK' if versions==d['versions'] else 'Ошибка'
 src=s[:4]+'1x' if re.fullmatch(r'(25|36|38)\.21.',s) else s
 rows.append(([f'TS {s}',n,', '.join(versions) or '—',status,src,d['url']],links))
counts=Counter(r[3] for r,_ in rows)
print(counts,total,size,len(errors),errors[:5])
with open('report.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['3GPP','ETSI TS','Скачанные версии','Статус','На схеме','Каталог ETSI']);w.writerows(r for r,_ in rows)
html=f'''<!doctype html><html lang="ru"><meta charset="utf-8"><title>3GPP · Ревизии ETSI</title>
<style>body{{font:16px system-ui;color:#193044;max-width:1020px;margin:40px auto;padding:0 16px}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}td,th{{padding:9px;text-align:left}}th{{background:#163853;color:white;position:sticky;top:0}}tr:nth-child(even){{background:#f0f6f8}}a{{color:#075b9f}}td a{{margin-right:14px}}.bad{{color:#a73917;font-weight:bold}}input{{padding:9px;margin:10px 0}}</style>
<h1>Спецификации 3GPP</h1><p>{len(rows)} номеров · {total} PDF · {size/1e6:.1f} МБ · OK {counts['OK']} · Не найдено {counts['Не найдено']} · Ошибок {counts['Ошибка']}</p>
<p>Версии отсортированы по убыванию. Номер ETSI открывает каталог, версия открывает локальный PDF. Серии 25.21x, 36.21x и 38.21x раскрыты по каталогу ETSI.</p>
<input type=search placeholder="Номер или статус" oninput="for(const r of document.querySelectorAll('tbody tr'))r.hidden=!r.textContent.toLowerCase().includes(this.value.toLowerCase())">
<table><thead><tr><th>3GPP</th><th>ETSI TS</th><th>Версии PDF</th><th>Статус</th><th>На схеме</th></tr></thead><tbody>'''
for (s,n,v,t,src,u),links in rows:
 html+=f'<tr><td>{s}</td><td><a href="{u}">{n}</a></td><td>{" ".join(links) or "—"}</td><td class="{"bad" if t!="OK" else ""}">{t}</td><td>{src}</td></tr>\n'
Path('report.html').write_text(html+'</tbody></table></html>',encoding='utf8')
Path('audit.json').write_text(json.dumps(errors,indent=2))


