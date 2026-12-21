import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
from mobile import Mobile
import sys
def folder(i):return dict(id=str(i),name='目录'+str(i),folder=True,size=0)
class Mock(Share):
 def __init__(self):
  self.sid='mock';self.cache={};self.guard=threading.RLock();self.code='';self.expire=float('inf');self.stop=lambda:False
  self.active=self.peak=self.calls=0
 def fetch(self,url):
  query=p.parse_qs(p.urlsplit(url).query)
  k=query['parent_id'][0];i=int(query.get('page_token',['0'])[0])
  with self.guard:
   self.calls+=1;self.active+=1;self.peak=max(self.peak,self.active)
  time.sleep(.04)
  files=[dict(kind='drive#file',id=f'{k}-{i}-{n}',parent_id=k,name=('旅行' if n==0 else '影片')+str(n)+'.mp4') for n in range(100)]
  with self.guard:self.active-=1
  return dict(share_status='OK',files=files,next_page_token=str(i+1) if i<3 else '')
def test(fn):
 sh=Mock();rows=[];first=[]
 def publish(part,*_):
  rows.extend(part)
  if not first and any(not f['folder'] for f,_,_ in part):first.append(time.perf_counter()-start)
 roots=[folder(i) for i in range(32)]
 start=time.perf_counter();assert fn(sh,roots,sh.stop,publish)==(False,[])
 elapsed=time.perf_counter()-start
 assert len(rows)==len({f['id'] for f,_,_ in rows})==12832
 assert sh.calls==128 and sh.peak<=4
 print('first %.3fs full %.3fs peak %d'%(first[0],elapsed,sh.peak))
 start=time.perf_counter();fn(sh,roots,sh.stop,lambda *a:None)
 print('warm %.3f, requests %d'%(time.perf_counter()-start,sh.calls-128));assert sh.calls==128
 return rows
rows=test(scan)
m=Mobile(None,scan);m.ver='test';m.add(rows)
v=m.api(dict(op='page',ver='test',start=0,q='旅行 MP4'))
assert v['cursor']==12832 and len(v['rows'])==128
print('mobile hits',len(v['rows']),'index',len(rows))
class Fail:
 def ls(self,k):raise RateLimit('429')
assert scan(Fail(),[folder(1)],lambda:False,lambda *a:None)[0]
print('rate limit stop OK')
