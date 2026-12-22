import os,tempfile
tmp=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=tmp.name
from main import *
from panels import Field
a=app();w=Main();w.stats=(1,0,0);w.share=object();w.indexed=True;w.files=3;w.folders=0
w.indexrows=[(dict(id=str(i),name=n,folder=False,size=i*1048576,hash=''), '/',()) for i,n in enumerate(['Red','Blue','Blue Red'],1)]
w.lock(False);w.find.setText('blue red');assert len(w.hits.items)==1
w.modeBox.setCurrentIndex(1);assert len(w.hits.items)==3
def click(d,text):next(x for x in d.findChildren(QPushButton) if x.text()==text).click()
def size():
 d=a.activeModalWidget()
 for x in d.findChildren(Field):x.setText('2')
 click(d,'应用范围')
QTimer.singleShot(100,size);w.size_dialog();assert len(w.hits.items)==1 and w.bounds==(2097152,2097152)
def library():
 d=a.activeModalWidget();d.findChild(QPlainTextEdit).setPlainText('BLUE blue，预告')
 d.findChild(QCheckBox).setChecked(True);click(d,'保存并应用')
QTimer.singleShot(100,library);w.word_dialog()
assert w.saved_words()==dict(text='blue 预告',auto=True) and not w.hits.items
assert b'blue' not in bytes(w.prefs.value('wordLibrary'))
print('desktop OK')
