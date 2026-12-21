import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
from PyQt6.QtTest import QTest
import tempfile
a=app();w=Main();w.show()
with tempfile.TemporaryDirectory() as td:
 w.prefs=QSettings(td+'/ui.ini',QSettings.Format.IniFormat)
 w.account.setText('迅雷 · 演示账号')
 w.link.setText('https://mypikpak.com/s/demo')
 w.insert(None,[dict(id='a',name='周末旅行',folder=True),dict(id='b',name='海岸日记.mp4',folder=False,size=12345678,hash='A'*40)])
 w.tab(0);w.src.topLevelItem(0).setCheckState(0,C.Checked)
 for mode in ['aurora','clay','aurora','clay']:
  w.set_theme(mode);QTest.qWait(250)
  assert len(w.choices())==1 and w.link.text().endswith('/demo')
  assert QSettings(td+'/ui.ini',QSettings.Format.IniFormat).value('theme')==mode
  w.grab().save('previews/Nova-'+mode+'.png')
  def close():
   d=a.activeModalWidget();d.grab().save('previews/Nova-'+mode+'-update.png');d.accept()
  QTimer.singleShot(130,close);message(w,'检查更新','基于 v1.0.0 · 已是最新正式版')
print('theme OK')
