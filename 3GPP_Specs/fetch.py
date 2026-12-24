from pathlib import Path
import concurrent.futures as cf,requests,re,json,time,threading,os
from urllib.parse import urljoin
os.chdir(Path(__file__).resolve().parent)
local=threading.local()
def fetch(job):
 s,url,v=job
 if not hasattr(local,'session'):local.session=requests.Session()
 get=local.session.get
 out=Path('TS_'+s);out.mkdir(exist_ok=True)
 for i in range(4):
  try:
   page=url+v+'_60/'
   r=get(page,timeout=30)
   if r.status_code==404:
    page=url+re.search('>('+re.escape(v)+r'_\d+)<',get(url,timeout=30).text)[1]+'/'
    r=get(page,timeout=30)
   r.raise_for_status()
   link=urljoin(page,re.search(r'href="([^"]+\.pdf)"',r.text,re.I)[1])
   path=out/link.split('/')[-1]
   if not path.exists():
    r=get(link,timeout=80);r.raise_for_status()
    assert r.content.startswith(b'%PDF') and b'%%EOF' in r.content[-2048:],link
    path.write_bytes(r.content)
   return [s,v,link,path.stat().st_size]
  except Exception as e:
   if i==3:return [s,v,str(e),0]
   time.sleep(2+i)
if __name__=='__main__':
 jobs=[(s,d['url'],v) for s,d in json.load(open('catalog.json')).items() for v in d['versions']]
 with cf.ThreadPoolExecutor(12) as pool,open('files.jsonl','w') as f:
  for fut in cf.as_completed([pool.submit(fetch,j) for j in jobs]):
   print(json.dumps(fut.result()),file=f,flush=True)
