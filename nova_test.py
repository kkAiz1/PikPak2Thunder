import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
import os,tempfile
from pathlib import Path
td=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=td.name
from main import *
from mobile import Mobile
from menus import tray_menu
from jobs import Jobs,pairing
from unittest.mock import patch
from PyQt6.QtTest import QTest
import updates,zipfile
root=Path(td.name)
def f(i):return dict(id=str(i),name='文件'+str(i)+'.mp4',folder=False,hash='D'*40,size=i)
class Demo:
 sid='demo';sub=None
def wait():
 for _ in range(300):
  QTest.qWait(12)
  if not w.busy:return
 raise AssertionError('timeout')
a=app();w=Main();w.show();w.open_jobs();w.mobile=Mobile(w,scan);w.mobile.persist()
secret=w.mobile.key
assert pairing(root/'PikPak2Thunder/mobile.dpapi')==secret
w.mobile.persist(True);assert secret!=w.mobile.key
w.share=Demo();w.insert(None,[f(10),f(2)]);w.sorter.setCurrentIndex(3)
assert w.src.topLevelItem(0).text(0)==f(2)['name']
w.src.topLevelItem(0).setCheckState(0,C.Checked)
w.enqueue();w.enqueue(([f(10)],w.share,'/稍后看/测试',''))
assert len(w.jobs.listing())==2
for theme in THEMES:
 w.set_theme(theme);QTest.qWait(90)
 m=tray_menu(w,w.show,icon);m.popup(w.mapToGlobal(QPoint(360,200)));QTest.qWait(100)
 if theme in ('aurora','clay'):m.grab().save('previews/Tray-'+theme+'.png')
 assert m.actions()[1].text()=='手机访问'
 m.close()
w.set_theme('aurora')
def snapshot(name):
 def take():
  d=a.activeModalWidget();d.grab().save('previews/Nova-'+name+'.png');d.reject()
 QTimer.singleShot(180,take)
snapshot('Queue');w.queue_dialog()
snapshot('Settings');w.settings()
calls=[]
class Fake(Cloud):
 def __init__(self):self.owner=lambda:True
 def thunder(self):return 1
 def api(self,*args):return {'addition':'{"username":"demo"}'}
 def transfer(self,plan,stop,report):
  for p,files in plan.items():
   for x in files:
    calls.append(x['id']);report(p,x,'已校验')
with patch('main.Cloud',Fake):
 w.queue_action('start');wait();w.pump();wait();w.pump()
 assert calls==['2','10'] and not w.jobs.listing(),(calls,w.jobs.listing())
 w.outcome.setCurrentIndex(2);assert w.log.topLevelItem(0).isHidden()
 w.outcome.setCurrentIndex(1);assert not w.log.topLevelItem(0).isHidden()
 b=Batch(Demo(),[f(3),f(4)],'/稍后看/测试','');w.jobs.add(b,[f(3)],'执行中')
 p=next(iter(b.todo));b.finished=[(p,b.todo[p][0],'已校验')];w.jobs.store(b,'执行中')
 w.jobs=Jobs(w.jobs.path);assert w.jobs.listing()[0]['status']=='已中断'
 w.queue_action('resume',b.jid);wait();assert calls==['2','10','4'],calls
class Cross(Cloud):
 def __init__(self):self.owner=lambda:True;self.cross=True
 def ensure(self,d):return {}
 def ls(self,d):
  if d=='/迅雷':return {'稍后看':{}}
  if d=='/迅雷/稍后看':return {'x':dict(is_dir=True,name='x')}
  return {'other':dict(name='other',is_dir=False,size=4,hash_info=dict(gcid='D'*40))}
res=[];Cross().transfer({'/迅雷/稍后看/y':[f(4)]},lambda:False,lambda p,f,s:res.append(s))
assert res==['重复已跳过']
z=root/'mock.zip'
with zipfile.ZipFile(z,'w') as archive:
 for n in ['PikPak2Thunder.exe','OL/openlist.exe','OL/LICENSE.txt','LICENSE.txt','使用说明.txt']:archive.writestr('PikPak2Thunder/'+n,b'test')
 archive.writestr('../outside',b'x')
try:updates.unpack(z,root/'bad','invalid');raise AssertionError()
except Problem:pass
updates.unpack(z,root/'ok','sha256:'+hashlib.sha256(z.read_bytes()).hexdigest())
assert not (root/'outside').exists()
print('queue, resume, DPAPI, cross, sorting, filtering, menus, settings, themes, update validation OK')
w.close()
