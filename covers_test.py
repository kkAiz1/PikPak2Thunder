import os,tempfile
os.environ['QT_QPA_PLATFORM']='offscreen'
tmp=tempfile.TemporaryDirectory();os.environ['LOCALAPPDATA']=tmp.name
from main import *
import covers,io
from PIL import Image
from PyQt6.QtTest import QTest
buf=io.BytesIO();Image.new('RGB',(224,140),'red').save(buf,'JPEG')
covers.get=lambda *a:buf.getvalue()
a=app();w=Main();w.show();w.share=object()
f=dict(id='test',folder=False,name='demo.mp4',size=1200,hash='A'*40)
w.insert(None,[f]);w.tab(0);QTest.qWait(200)
assert not w.src.covers.icons
w.prefs.setValue('covers',True)
w.src.viewport().update();QTest.qWait(450)
def check(view):
 assert any(view.covers.icons.values())
 pic=view.viewport().grab().toImage()
 pixels=sum(pic.pixelColor(x,y).red()>240 and pic.pixelColor(x,y).green()<20 for x in range(220) for y in range(50))
 print('cover pixels',pixels);assert pixels>700
check(w.src)
w.hits.reset_items([(f,'/',())]);w.query='demo';w.tab(0);QTest.qWait(450);check(w.view)
from types import SimpleNamespace
from unittest.mock import patch
sh=SimpleNamespace(_links={'test':'https://api-drive.mypikpak.com/video'})
with patch('covers.request.build_opener', side_effect=AssertionError):
 assert covers.fetch(sh,'test')==b''
