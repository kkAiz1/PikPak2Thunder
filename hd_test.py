import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
a=app();w=Main();w.account.setText('迅雷  演示账号  ·  已连接')
w.insert(None,[dict(id='x',name='旅行影像'*25,folder=False,size=2345678900,hash='A'*40)])
for width,height in [(1140,800),(960,610)]:
 w.resize(width,height);pix=w.grab();d=w.devicePixelRatioF()
 assert abs(pix.width()-w.width()*d)<=1
 assert w.view.font().pixelSize()==w.src.font().pixelSize()==w.log.font().pixelSize()==16
 assert icon('file').pixmap(QSize(20,20),d).width()==round(20*d)
 for btn in [w.start,w.browse,w.parse,w.account,w.movebtn,w.managebtn]:
  assert btn.width()>=btn.sizeHint().width()-1,(btn.text(),btn.width(),btn.sizeHint())
 print(d,w.size(),pix.size(),w.link.width())
