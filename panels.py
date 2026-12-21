from PyQt6.QtCore import *
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from pathlib import Path

def light():
 return bool(QApplication.instance().property('clay'))

def soft_shadow(w,shade='#58bd7694',blur=17,offset=5):
 effect=QGraphicsDropShadowEffect(w);effect.setColor(QColor(shade));effect.setBlurRadius(blur);effect.setOffset(1,offset)
 w.setGraphicsEffect(effect)

def clay(p,r,colors,radius=24):
 if QApplication.instance().property('look')=='paper':
  plate(p,r,radius,QColor('#407d87' if colors[0]=='#ffabc3' else '#e1eef3' if colors[0]=='#fff3f8' else '#fafcfd'),QColor('#c1d4de'));return
 p.setRenderHint(QPainter.RenderHint.Antialiasing)
 p.setPen(Qt.PenStyle.NoPen)
 g=QLinearGradient(r.topLeft(),r.bottomRight())
 for x,col in zip((0,.45,1),colors):g.setColorAt(x,QColor(col))
 p.setBrush(g);p.drawRoundedRect(r,radius,radius)
 p.setBrush(Qt.BrushStyle.NoBrush)
 for n in range(5):
  rim=QLinearGradient(r.topLeft(),r.bottomLeft())
  rim.setColorAt(0,QColor(255,255,255,165//(n+1)));rim.setColorAt(.5,QColor(255,255,255,15));rim.setColorAt(1,QColor(172,71,107,45//(n+1)))
  p.setPen(QPen(rim,1.25));p.drawRoundedRect(r.adjusted(n,n,-n,-n),radius-n,radius-n)
def plate(p,rect,radius,fill,rim=None):
 p.setRenderHint(QPainter.RenderHint.Antialiasing)
 d=p.device().devicePixelRatioF()
 rect=QRectF(rect).adjusted(1/d,1/d,-1/d,-1/d)
 p.setBrush(fill);p.setPen(QPen(rim,1/d) if rim else Qt.PenStyle.NoPen)
 if radius is None:
  size=min(rect.width(),rect.height())
  circle=QRectF(0,0,size,size);circle.moveCenter(rect.center());p.drawEllipse(circle)
 else:
  radius=min(radius,rect.height()/2)
  p.drawRoundedRect(rect,radius,radius)

class Selection(QWidget):
 def paintEvent(self,e):
  p=QPainter(self)
  if light():clay(p,QRectF(self.rect()).adjusted(1,1,-1,-1),('#fff3f8','#ffd4e6','#ffc2db'),19)
  else:plate(p,self.rect(),15,QColor(255,255,255,34))
  p.end()

class Field(QLineEdit):
 def paintEvent(self,e):
  p=QPainter(self)
  if light():
   g=QLinearGradient(0,0,0,self.height())
   for y,c in [(0,'#eab6cb'),(.15,'#fce2e3'),(.55,'#fff4ef'),(1,'#fffaf9')]:g.setColorAt(y,QColor(c))
   plate(p,self.rect(),20,g,QColor('#eb719c' if self.hasFocus() else '#fffcfa'))
  else:plate(p,self.rect(),15,QColor(255,255,255,27 if self.hasFocus() else 18),QColor('#aea8f9') if self.hasFocus() else QColor(255,255,255,42));p.end()
  super().paintEvent(e)

class Frame:
 def setup(self):
  self.setWindowFlag(Qt.WindowType.FramelessWindowHint,True)
  self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
  self.setContentsMargins(8,54,8,9)
  self.caption=QLabel(self);self.caption.setTextFormat(Qt.TextFormat.PlainText)
  self.caption.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
  self.caption.setStyleSheet('font-size:19px;font-weight:700;background:transparent')
  self.windowTitleChanged.connect(self.caption.setText);self.caption.setText(self.windowTitle())
  self.x=QPushButton('×',self);self.x.setAccessibleName('关闭');self.x.setFixedSize(30,30)
  self.x.setAutoDefault(False);self.x.setCursor(Qt.CursorShape.PointingHandCursor)
  self.x.setStyleSheet('QPushButton{font-size:22px;font-weight:400;min-height:0;padding:0;border:0;border-radius:15px;background:rgba(255,255,255,21)}QPushButton:hover{background:rgba(255,255,255,48)}')
  if light():self.x.setStyleSheet('font-size:22px;min-height:0;padding:0;border:none;border-radius:15px;background:#ffdae6')
  self.x.clicked.connect(self.reject)
 def resizeEvent(self,e):
  super().resizeEvent(e)
  if hasattr(self,'caption'):
   self.caption.setGeometry(29,17,self.width()-98,36);self.x.move(self.width()-55,20)
 def mousePressEvent(self,e):
  if e.button()==Qt.MouseButton.LeftButton and e.position().y()<54:self.windowHandle().startSystemMove()
  else:super().mousePressEvent(e)
 def paintEvent(self,e):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  r=QRectF(self.rect()).adjusted(6,5,-6,-8)
  p.setPen(Qt.PenStyle.NoPen)
  for n in range(6):
   p.setBrush(QColor(0,0,0,10));p.drawRoundedRect(r.adjusted(-n,2-n,n,2+n),22+n,22+n)
  g=QLinearGradient(r.topLeft(),r.bottomRight())
  for t,c in [(0,'#494779'),(.45,'#303244'),(.78,'#292f3b'),(1,'#25464a')]:g.setColorAt(t,QColor(c))
  if QApplication.instance().property('look') in ('dusk','ocean'):
   g=QLinearGradient(r.topLeft(),r.bottomRight());g.setColorAt(0,QColor('#81463d' if QApplication.instance().property('look')=='dusk' else '#16596a'));g.setColorAt(1,QColor('#282539'))
  if light():clay(p,r,('#fff9f9','#fff5ed','#ffe4df'),22)
  else:plate(p,r,21,g,QColor(255,255,255,68))
  p.end()

class Panel(Frame,QDialog):
 def __init__(self,parent=None):
  super().__init__(parent);self.setup()

def message(parent,title,body,ask=False,action='确认移除'):
 d=Panel(parent);d.setWindowTitle(title);d.setMinimumWidth(398)
 l=QVBoxLayout(d);l.setContentsMargins(21,7,21,18);l.setSpacing(22)
 label=QLabel(body);label.setTextFormat(Qt.TextFormat.PlainText);label.setWordWrap(True)
 label.setStyleSheet('font-size:15px');l.addWidget(label)
 row=QHBoxLayout();row.addStretch();l.addLayout(row)
 if ask:
  cancel=QPushButton('取消');cancel.clicked.connect(d.reject);row.addWidget(cancel);cancel.setDefault(True)
 ok=QPushButton('确认覆盖' if title=='确认覆盖' else action if ask else '知道了');ok.setObjectName('blue');ok.clicked.connect(d.accept);row.addWidget(ok)
 ok.setDefault(not ask)
 result=d.exec();d.deleteLater();return bool(result)

class TextDialog(Panel):
 def setTextValue(self,text):self.entry.setText(text)
 @classmethod
 def getText(cls,parent,title,body,text=''):
  d=cls(parent);d.setWindowTitle(title);d.setMinimumWidth(470)
  l=QVBoxLayout(d);l.setContentsMargins(21,7,21,18);l.setSpacing(14)
  info=QLabel(body);info.setTextFormat(Qt.TextFormat.PlainText);info.setWordWrap(True);l.addWidget(info)
  d.entry=Field(text);d.entry.selectAll();l.addWidget(d.entry)
  row=QHBoxLayout();row.addStretch();l.addLayout(row)
  for caption,fn in [('取消',d.reject),('确定',d.accept)]:
   b=QPushButton(caption);b.clicked.connect(fn);row.addWidget(b)
  b.setDefault(True);b.setObjectName('blue');d.entry.setFocus()
  ok=d.exec();value=d.entry.text();d.deleteLater();return value,bool(ok)

class Files(Frame,QFileDialog):
 def __init__(self,parent):
  super().__init__(parent)
  self.setOption(QFileDialog.Option.DontUseNativeDialog,True)
  self.setOption(QFileDialog.Option.DontConfirmOverwrite,True)
  self.setup();self.resize(825,540);self.setSizeGripEnabled(True)
  self.setStyleSheet('QFileDialog QLineEdit,QFileDialog QComboBox{min-height:33px;background:#36394b;color:white;border-radius:9px;border:1px solid #595d71} QFileDialog QToolButton{background:#bfc7df;color:#242838;border:0;border-radius:6px;padding:4px} QFileDialog QAbstractItemView{font-size:14px;background:#272b39} QFileDialog QTreeView::item{height:27px} QFileDialog QPushButton{min-height:34px;border-radius:17px} QFileDialog QComboBox QAbstractItemView{color:white;background:#303446}')
  if light():self.setStyleSheet(self.styleSheet().replace('#36394b','#fff4f1').replace('color:white','color:#593650').replace('#272b39','#fff8f5').replace('#303446','#fff3fb').replace('#595d71','#e8c1d3'))
 def accept(self):
  files=self.selectedFiles()
  if files and self.acceptMode()==QFileDialog.AcceptMode.AcceptSave and Path(files[0]).is_file():
   if not message(self,'确认覆盖','文件已存在，是否覆盖？',True):return
  super().accept()
 @classmethod
 def choose(cls,parent,title,initial,pattern,save):
  d=cls(parent);d.setWindowTitle(title);d.setNameFilter(pattern)
  d.setAcceptMode(QFileDialog.AcceptMode.AcceptSave if save else QFileDialog.AcceptMode.AcceptOpen)
  d.setFileMode(QFileDialog.FileMode.AnyFile if save else QFileDialog.FileMode.ExistingFile)
  for role,value in [('LookIn','位置'),('FileName','文件名'),('FileType','类型'),('Accept','保存' if save else '打开'),('Reject','取消')]:
   d.setLabelText(getattr(QFileDialog.DialogLabel,role),value)
  d.setDirectory(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DocumentsLocation))
  if initial:d.selectFile(initial);d.setDefaultSuffix(Path(initial).suffix.lstrip('.'))
  value=d.selectedFiles()[0] if d.exec() else ''
  d.deleteLater();return value,pattern
 @classmethod
 def getSaveFileName(cls,*args):return cls.choose(*args,True)
 @classmethod
 def getOpenFileName(cls,*args):return cls.choose(*args,False)
