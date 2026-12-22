import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from core import *
from unittest.mock import patch
from collections import Counter
def f(n,i):return dict(name=n,hash=f'{i:040X}',size=i,folder=False)
class Fake(Cloud):
 def __init__(self):self.owner=lambda:True;self.now={};self.sent=[]
 def ensure(self,p):return self.now
 def ls(self,p):return self.now
 @contextmanager
 def source(self,items):
  self.src={x['name']:dict(size=x['size'],hash_info=json.loads(x['hashinfo'])) for x in items}
  yield '/test'
 def api(self,route,body):
  assert route=='fs/copy'
  if 'bad.mp4' in body['names']:raise Problem('mock')
  for n in body['names']:
   assert n.casefold() not in self.now
   self.sent.append(n);self.now[n.casefold()]=self.src[n]
with patch('core.time.sleep'):
 c=Fake();items=[f('a.mp4',1),f('a.mp4',2),f('a.mp4',2),f('bad.mp4',3),f('test\n\n\n\n.mp4',4),f('..',5),f('last.mp4',6)]
 r=[];c.transfer({'/test':items},lambda:False,lambda p,f,t:r.append(t))
 assert len(r)==7 and r.count('已校验')==4 and r.count('重复已跳过')==1 and 'a (1).mp4' in c.sent and all('\n' not in n for n in c.sent),Counter(r)
 c.transfer({'/test':[f('a.mp4',2),f('a.mp4',7)]},lambda:False,lambda p,f,t:r.append(t))
 assert len(c.sent)==5 and 'a (2).mp4' in c.sent
 print('name cleaning, isolated failure, duplicate and collision OK')
