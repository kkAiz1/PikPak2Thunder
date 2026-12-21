import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
from PyQt6.QtTest import QTest
from unittest.mock import patch
from mobile import Mobile
import tempfile
def f(k,n,h='A',d=False):return dict(id=k,name=n,hash=h*40,size=123456789,folder=d)
class Demo:
 mode='系统代理'
 def __init__(self,*args):pass
 def root(self):return [f('1','周末旅行',d=True),f('2','城市摄影',d=True),f('3','海岸日记.mp4'),f('4','旅行手记.pdf','B'),f('5','晨间随拍.jpg','C'),f('6','海浪录音.m4a','D')]
 def ls(self,k):time.sleep(.1);return [f('7','旅行日记.MKV')] if k=='1' else []
a=app();w=Main();w.show();w.account.setText('迅雷 · 演示账号')
with tempfile.TemporaryDirectory() as td:
 w.favs=Favorites(Path(td)/'favorites.json')
 m=Mobile(w,scan)
 url='https://mypikpak.com/s/demo'
 m.api(dict(op='favorites',action='save',url=url+'?x=test',name='旅行'))
 assert w.favs.edit()=={url:'旅行'}
 assert not m.api(dict(op='favorites',action='delete',url=url))['entries']
with patch('main.Share',Demo):
 w.link.setText(url);w.load()
 for _ in range(100):
  QTest.qWait(10)
  if w.indexed:break
assert not w.busy and w.indexed and len(w.indexrows)==7
w.types.setCurrentText('视频');assert w.hits.rowCount()==2
w.types.setCurrentText('重复副本');assert w.hits.rowCount()==1
w.types.setCurrentIndex(0)
w.src.topLevelItem(0).setCheckState(0,C.Checked)
QTest.qWait(350);w.grab().save('previews/plus.png')
w.tabs[1].click();QTest.qWait(450)
assert w.pill.geometry()==w.tabs[1].geometry(),(w.pill.geometry(),w.tabs[1].geometry())
w.tabs[0].click();QTest.qWait(400)
class CloudMock(Cloud):
 def __init__(self):self.owner=lambda:True
 def ensure(self,d):return {'a':dict(name='a',size=123456789,is_dir=False,hash_info=dict(gcid='A'*40))}
 def ls(self,d):return {'z':dict(name='z',size=123456789,is_dir=False,hash_info=dict(gcid='B'*40))} if hasattr(self,'sent') else {}
 @contextmanager
 def source(self,items):
  assert len(items)==1;yield '/fake'
 def api(self,route,d):assert d['names']==['z'];self.sent=True
r=[]
with patch('core.time.sleep',lambda x:None):
 CloudMock().transfer({'/迅雷/稍后看':[f('1','b'),f('2','z','B'),f('3','x','B')]},lambda:False,lambda d,f,t:r.append(t))
assert r==['重复已跳过','已校验','重复已跳过'],r
print('preload filters duplicates favorites navigation OK')
