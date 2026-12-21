import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
from PyQt6.QtTest import QTest
a=app();w=Main()
def wait():
 for i in range(2500):
  a.processEvents()
  if not w.busy:return
  time.sleep(.01)
 raise AssertionError()
def f(k,name,d=True):return dict(name=name,id=k,folder=d,hash='A'*40,size=280003330)
class Demo:
 calls=0
 def ls(self,k):
  self.calls+=1
  time.sleep(.05)
  return {'a':[f('c','山海旅行'),f('d','旅行日记.mp4',False)],'b':[f('e','旅行日记.mp4',False)],'c':[f('g','旅行相册.zip',False),f('h','风景.mov',False)]}[k]
w.share=Demo();w.roots=[f('a','作品集'),f('b','影像档案')]
w.insert(None,w.roots);w.lock(False);w.tab(0)
w.find.setText('旅行');w.search();wait()
print(w.scanlabel.text())
assert len(w.hits.items)==4 and w.stack.currentIndex()==3
w.hits.setData(w.hits.index(0,0),2,Qt.ItemDataRole.CheckStateRole)
assert w.start.isEnabled()
w.grab().save('previews/Nova-Search.png')
w.setall(True);assert len(w.choices())==3
w.find.setText('旅行 ZIP');assert len(w.hits.items)==1 and not w.choices() and w.share.calls==3
w.find.setText('旅行');w.setall(True)
plans=[]
Cloud.__init__=lambda self:None
Cloud.transfer=lambda self,plan,*args:plans.append(plan)
w.begin();wait()
assert len(plans[0]['/迅雷/稍后看/山海旅行'])==2
assert len(plans[0]['/迅雷/稍后看/单个文件'])==2
w.tab(0);w.find.clear();assert w.stack.currentIndex()==0 and not w.choices()
w.indexed=False;w.find.setText('作品集');w.search()
for _ in range(10):
 a.processEvents();time.sleep(.002)
assert w.scanning and w.hits.rowCount()==1
w.setall(True);w.begin();wait();assert len(plans)==2 and not w.indexed
w.tab(0);w.search();wait();assert w.indexed
print('selection, dedup, transfer, resume OK')
