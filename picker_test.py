import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
from PyQt6.QtTest import QTest
import tempfile
a=app();w=Main();w.show();QTest.qWait(250)
with tempfile.TemporaryDirectory() as folder:
 w.prefs=QSettings(folder+'/prefs.ini',QSettings.Format.IniFormat)
 w.set_theme('aurora',False)
 for name in ('aurora','clay'):
  w.themeButton.click();QTest.qWait(180);d=w.picker
  assert d.isVisible() and d.options[int(name=='clay')].isChecked()
  assert d.pos().x()+7==w.themeButton.mapToGlobal(QPoint()).x()
  d.grab().save('previews/Nova-Picker-'+name+'.png')
  if name=='aurora':QTest.mouseClick(d.options[1],Qt.MouseButton.LeftButton)
  else:
   QTest.keyClick(d,Qt.Key.Key_Up);QTest.keyClick(d,Qt.Key.Key_Return)
  QTest.qWait(180);assert w.theme!=name,w.theme
 w.themeButton.click();QTest.qWait(80);QTest.keyClick(w.picker,Qt.Key.Key_Escape);QTest.qWait(80)
 assert not w.themeButton.property('expanded')
 print('picker OK',w.devicePixelRatioF())
