import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
a=app();w=Main()
def folder(n):return dict(name=n,id=n,folder=True)
def file(n):return dict(name=n,id=n,folder=False,size=500,hash='0'*40)
class Listing:
 def ls(self,key):return {'合集':[folder('相册'),folder('空目录'),file('视频.mp4')],'空目录':[],'相册':[file('照片.jpg')]}[key]
w.share=Listing()
w.insert(None,[folder('合集'),file('单独.mp4')])
p=w.src.topLevelItem(0);q=w.src.topLevelItem(1)
plans=[]
Cloud.__init__=lambda self:None
Cloud.transfer=lambda self,plan,*args:plans.append(plan)
def test(want):
 w.begin()
 while w.busy:a.processEvents();time.sleep(.01)
 got={k:[i['name'] for i in v] for k,v in plans[-1].items()}
 assert got==want,got
 print('OK',got)
p.setCheckState(0,C.Checked);w.dst.clear()
expected={'/迅雷/稍后看/合集':['视频.mp4'],'/迅雷/稍后看/合集/相册':['照片.jpg'],'/迅雷/稍后看/合集/空目录':[]}
test(expected)
w.dst.setText('/稍后看/单个文件');q.setCheckState(0,C.Checked)
test({**expected,'/迅雷/稍后看/单个文件':['单独.mp4']})
w.insert(p,w.share.ls('合集'));w.setall(False)
p.child(0).setCheckState(0,C.Checked);test({'/迅雷/稍后看/相册':['照片.jpg']})
w.setall(False);w.insert(p.child(0),w.share.ls('相册'));p.child(0).child(0).setCheckState(0,C.Checked);test({'/迅雷/稍后看/单个文件':['照片.jpg']})
w.setall(True);test({**expected,'/迅雷/稍后看/单个文件':['单独.mp4']})
w.tab(0);w.resize(810,610);w.grab().scaledToWidth(650,Qt.TransformationMode.SmoothTransformation).save('previews/small.png')
