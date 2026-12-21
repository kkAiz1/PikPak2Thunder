import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
from unittest.mock import patch
a=app();w=Main()
def wait():
 for _ in range(500):
  a.processEvents()
  if not w.busy:return
  time.sleep(.01)
 raise AssertionError()
class Demo:
 def ls(self,k):
  if k=='root':return [dict(id='sub',folder=True,name='子目录'),dict(id='next',folder=True,name='其他目录')]
  return [dict(id=k+'f',folder=False,name=k+'.mp4',size=100,hash='B'*40)]
paths=[]
def one(self,plan,stop,report):
 p,fs=next(iter(plan.items()));paths.append(p)
 if p.endswith('/子目录'):raise Rejected(p)
 self.opened(p)
 for f in fs:report(p,f,'已校验')
Cloud.__init__=lambda self:setattr(self,'owner',lambda:True)
Cloud._one=one
w.share=Demo();w.insert(None,[dict(folder=True,id='root',name='原目录')]);w.setall(True)
w.custom.setText('我的收藏');w.begin();wait()
assert w.again.isEnabled() and w.again.text()=='改名并重试' and len(w.rows)==3,w.rows
w.grab().save('previews/desktop.png')
paths.clear()
def accept():
 dlg=a.activeModalWidget()
 assert isinstance(dlg,TextDialog)
 dlg.setTextValue('新目录');dlg.accept()
QTimer.singleShot(100,accept);w.again.click();wait()
assert paths==['/迅雷/稍后看/我的收藏/新目录'] and not w.again.isEnabled(),paths
assert len(w.rows)==2 and all(r[0]=='已校验' for r in w.rows)
w.clear_results();assert not w.work and not w.rows
print('desktop retry OK')
