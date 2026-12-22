from main import *
import mobile,tempfile
from jobs import seal
class ShareMock:
 sid='demo';sub=None;mode='demo'
 def __init__(self,url):self.guard=threading.Lock();self.cache={}
 def root(self):return [folder.copy()]
 def ls(self,key):return self.cache[key]
 def pages(self,*a):raise AssertionError('network scan')
folder=dict(name='folder',folder=True,id='test',size=0,hash='')
mobile.Share=ShareMock
with tempfile.TemporaryDirectory() as t:
 si.directory=Path(t)
 p=si.location(ShareMock(''),'pinned')
 rows=[(folder,'/',())]+[(dict(name='Film'+str(i),folder=False,id=str(i),size=i,hash=''),'/folder',('test',)) for i in range(1350)]
 p.write_bytes(seal([[folder],rows]))
 for scope in ('private','shared','desktop'):
  si.clear(scope)
  m=mobile.Mobile(None,scan)
  if scope=='private':m.desktop=None
  if scope=='desktop':
   sh=ShareMock('');si.configure(sh,scope,False);seen=[]
   assert scan(sh,sh.root(),lambda:False,lambda r,*args:seen.extend(r))==(False,[]) and len(seen)==1351
   break
  ver=m.api(dict(op='load',url='',persist=False,preload=False))['ver']
  while m.reading:time.sleep(.01)
  assert m.complete and m.folders==1 and len(m.index)==1351
  m.api(dict(op='open',ver=ver,id='test'))
  cursor=0;count=0
  while cursor<len(m.index):
   r=m.api(dict(op='page',path='/folder',start=cursor,ver=ver));count+=len(r['rows']);cursor=r['cursor']
  assert count==1350
  previous=m.index
  assert m.api(dict(op='load',url='',persist=False,preload=False))['ver']!=ver
  assert m.index is previous and not m.reading
  si.write_pin(p,[folder],rows[:2])
  m.api(dict(op='load',url='',persist=False,preload=False))
  while m.reading:time.sleep(.01)
  assert len(m.index)==2 and m.index is not previous
  si.write_pin(p,[folder],rows)
 print('pinned isolation, restore, pagination OK')

# Pagination and full selection with a large synthetic result set.
m=mobile.Mobile(None,scan)
m.ver='demo';m.complete=True
m.add((dict(id=str(i),name='旅行'+str(i),size=i,folder=False,hash=''),'/演示',()) for i in range(2700))
query=dict(ver=m.ver,op='page',q='旅行',paged=True,sort=4)
first=m.api(dict(query,start=0))
assert first['total']==2700 and len(first['rows'])==100 and first['rows'][0][3]==2699
assert m.api(dict(query,start=100))['rows'][0][3]==2599
assert sum(len(m.api(dict(query,start=i,idsOnly=True))['ids']) for i in (0,1500))==2700
assert m.api(dict(query,start=0,exclude='演示'))['total']==0
