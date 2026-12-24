import requests, re, json, concurrent.futures, time, threading
from pathlib import Path
local=threading.local()
def check(s):
 n='1'+s.replace('.','')
 url=f'https://www.etsi.org/deliver/etsi_ts/{n[:4]}00_{n[:4]}99/{n}/'
 if not hasattr(local,'session'):local.session=requests.Session()
 for i in range(4):
  try:
   r=local.session.get(url,timeout=25)
   if r.status_code==404:return s,dict(url=url,status=404,versions=[])
   r.raise_for_status()
   v=set(re.findall(r'>(\d+\.\d+\.\d+)_\d+<',r.text))
   assert v,r.text[:80]
   return s,dict(url=url,status=200,versions=sorted(v,key=lambda x:tuple(map(int,x.split('.'))),reverse=True)[:3])
  except Exception as e:
   if i==3: raise
   time.sleep(2)
with concurrent.futures.ThreadPoolExecutor(5) as pool:
 data=dict(pool.map(check,Path('specs.txt').read_text().split()))
Path('catalog.json').write_text(json.dumps(data,indent=2))
print([(s,d) for s,d in data.items() if len(d['versions'])<3])
