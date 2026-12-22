import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
from jobs import Jobs
from mobile import Mobile
import tempfile
def f(i,n,d=False):return dict(id=i,name=n,folder=d,size=1200,hash='A'*40)
root=f('r','旅行合集',True)
class Demo:
 sid='demo';sub=None
 def ls(self,k):
  return {'r':[f('a','海边',True),f('b','花絮合集',True),f('t','旅行-预告.mp4')],'a':[f('1','旅行-01.mp4')],'b':[f('c','第一季',True)],'c':[f('2','旅行-01.mp4')]}[k]
a=app();w=Main();w.stats=(4,0,0);w.share=s=Demo();w.roots=[root];w.indexed=True;w.indexrows=[];w.files=3;w.folders=4
scan(s,[root],lambda:False,lambda data,*args:w.indexrows.extend(data))
w.lock(False);w.account.setText('迅雷 · 演示账号');w.find.setText('旅行-01');assert len(w.hits.items)==2
w.exclude.setText('花絮，预告');assert [i[0]['id'] for i in w.hits.items]==['1']
w.find.setText('旅行');w.setall(True);assert w.choices()==[root]
w.resize(1130,780);w.grab().scaledToWidth(880,Qt.TransformationMode.SmoothTransformation).save('previews/Filter-Desktop.png')
w.find.clear();assert {i[0]['id'] for i in w.hits.items}=={'r','a','1'}
m=Mobile(w,scan);m.ver='test';m.add(w.indexrows)
for query in ['旅行-01','']:
 res=m.api(dict(op='page',start=0,ver='test',q=query,exclude='花絮 预告',kind='视频'))
 assert [i[0] for i in res['rows']]==['1']
with tempfile.TemporaryDirectory() as t:
 w.open_jobs(Path(t)/'jobs.db')
 w.setall(True);w.enqueue();b=w.jobs.restore(w.jobs.listing()[0]['id'],lambda:False);assert b.excluded==['花絮','预告']
 del b.jid;b.share=s
 class TestCloud:
  def transfer(self,plan,*args):
   for path in plan:self.opened(path)
   assert all('花絮' not in p for p in plan)
   assert [x['id'] for files in plan.values() for x in files]==['1']
   print('folder and queue OK')
 b.run(lambda:False,lambda n:None,lambda *args:None,TestCloud)
print('all filters OK')
