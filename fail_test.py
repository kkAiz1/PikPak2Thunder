import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from core import *
import core
sample=dict(name='offline-test.mp4',hash='B'*40,size=1024,folder=False)
class Fake(Cloud):
 def __init__(self):self.owner=lambda:True
 def ensure(self,p):return {}
 def ls(self,p):return {}
 @contextmanager
 def source(self,items):
  assert all(set(i)=={'name','hashinfo','size','modified'} for i in items)
  yield '/local'
 def api(self,route,body):
  assert route=='fs/copy'
  assert body['names']==[sample['name']]
r=[]
core.time.sleep=lambda n:None
Fake().transfer({'/迅雷/测试':[sample]},lambda:False,lambda d,f,t:r.append(t))
assert r==['未确认秒传']
print('miss OK')
