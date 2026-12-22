import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
import tempfile,os
import search_index as si
def f(k,name,d=False):return dict(name=name,id=str(k),folder=d,hash='A'*40,size=12)
class Demo:
 sid='demo';sub=None
 def __init__(self):self.calls=0
 def ls(self,k):
  self.calls+=1
  return [f(i,'旅行 海边 '+str(i)+('.mp4' if i%2 else ' 花絮.mp4')) for i in range(30000)]
roots=[f('a','目录',True)]
with tempfile.TemporaryDirectory() as t:
 si.directory=Path(t)
 def run(enabled=True,scope='desktop',expected=1):
  s=Demo();si.configure(s,scope,enabled);out=[]
  start=time.monotonic()
  assert scan(s,roots,lambda:False,lambda rows,*a:out.extend(rows))==(False,[])
  assert len(out)==30001 and s.calls==expected
  print('calls',s.calls,'time',round(time.monotonic()-start,3),s.index_note)
  return out
 run(False);assert not list(si.directory.iterdir())
 run();rows=run(expected=0)
 path=next(si.directory.glob('desktop*.idx'))
 assert '海边'.encode() not in path.read_bytes()
 run(scope='private')
 path.write_bytes(b'broken');run()
 os.utime(path,(0,0));run()
 roots[0]['name']='更新';run()
 si.clear('desktop');assert not path.exists()
 assert len(list(si.directory.iterdir()))==1
 run(False)
 a=app();sys.excepthook=sys.__excepthook__;w=Main();w.share=Demo();w.stats=(1,0,0);w.indexed=True;w.indexrows=rows;w.roots=roots;w.lock(False)
 w.find.setText('旅行 海边');w.exclude.setText('花 预告');assert len(w.hits.items)==15000
 w.exclude.setText('花儿');assert len(w.hits.items)==30000
 w.find.setText('旅行，海边');w.exclude.setText('花絮 预告');w.setall(True);assert len(w.choices())==15000
 b=Batch(w.share,w.choices(),'/稍后看/单个文件','新目录');assert list(b.todo)==[ROOT+'/新目录'] and len(b.todo[ROOT+'/新目录'])==15000
 print('indexed selection OK')
