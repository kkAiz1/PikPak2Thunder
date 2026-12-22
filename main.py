import skins
from core import *
from features import status_visible,Features,THEMES,SORTS,FileItem,category
from panels import Panel,TextDialog,Files,message,plate,Selection,Field,light,clay,soft_shadow
from extras import Favorites,VERSION,RELEASE,latest,KINDS,accepts,mark
from batch import Batch,ROOT,under
import math
from collections import Counter
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from PyQt6.QtSvg import QSvgRenderer

paths={
'person':'M16 8a4 4 0 1 1-8 0a4 4 0 1 1 8 0M4 21A8 7 0 0 1 20 21',
'trash':'M3 6H21M6 6L7 21H17L18 6M9 6V3H15V6M10 10V17M14 10V17',
'min':'M5 12H19','max':'M5 5H19V19H5Z','restore':'M8 8H19V19H8ZM5 15H3V3H15V5','close':'M5 5L19 19M19 5L5 19',
'link':'M10 13a5 5 0 0 0 7.3.3l3-3a5 5 0 0 0-7-7l-1.8 1.8M14 11a5 5 0 0 0-7.3-.3l-3 3a5 5 0 0 0 7 7l1.8-1.8',
'folder':'M3 19V5Q3 4 5 4H10L13 7H20Q21 7 21 9V18Q21 20 19 20H5Q3 20 3 19ZM3 10H21',
'file':'M6 3H14L19 8V21H6ZM14 3V9H19M9 13H16M9 17H14',
'cloud':'M6 18A5 5 0 0 1 6 8A7 7 0 0 1 19 10A4 4 0 1 1 19 18ZM9 13L11 15L16 10',
'up':'M12 21V4M5 11L12 4L19 11',
'shield':'M12 2L21 6V11Q21 18 12 22Q3 18 3 11V6ZM8 12L11 15L16 9',
'next':'M4 12H20M14 6L20 12L14 18',
'stop':'M5 5H19V19H5Z',
'bolt':'M14 2L4 14H11L10 22L20 9H13Z',
'out':'M10 5H4V20H19V14M13 4H20V11M20 4L10 14',
'export':'M12 3V15M7 10L12 15L17 10M3 16V20H21V16',
'list':'M8 6H21M8 12H21M8 18H21M3 6H4M3 12H4M3 18H4',
'clip':'M9 5H6Q4 5 4 7V19Q4 21 6 21H18Q20 21 20 19V7Q20 5 18 5H15M9 3H15V7H9ZM8 12H16M8 16H14',
'search':'M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10M15 15L21 21'}
from functools import lru_cache

def vector(body,w=24,h=24):
 return QByteArray(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>'.encode())

class VectorIcon(QIconEngine):
 def __init__(self,data):
  super().__init__();self.data=data;self.svg=QSvgRenderer(data)
 def clone(self):return VectorIcon(self.data)
 def paint(self,p,rect,mode,state):
  p.save()
  if mode==QIcon.Mode.Disabled:p.setOpacity(.8)
  p.setRenderHint(QPainter.RenderHint.Antialiasing)
  if skins.current():
   if getattr(self,'look',None)!=skins.key():
    self.look=skins.key();c=skins.current();text=bytes(self.data).decode()
    for a,b in [('#1c2031',c.on),('#c1b8ff',c.focus),('#a5dbf4',c.sub),('#f0efff',c.ink),('#d8dae6',c.sub),('#e1e3ff',c.ink)]:text=text.replace(a,b)
    self.custom=QSvgRenderer(QByteArray(text.encode()))
   self.custom.render(p,QRectF(rect))
  elif light():
   if not hasattr(self,'pastel'):
    content=bytes(self.data).decode()
    for c in ['#f0efff','#e1e3ff','#1c2031','#d8dae6','#c1b8ff','#a5dbf4']:
     content=content.replace(c,{'#1c2031':'#612338','#c1b8ff':'#d45e8b','#a5dbf4':'#9470c7'}.get(c,'#734968'))
    self.pastel=QSvgRenderer(QByteArray(content.encode()))
   self.pastel.render(p,QRectF(rect))
  else:self.svg.render(p,QRectF(rect))
  p.restore()
 def pixmap(self,size,mode,state):
  px=QPixmap(size);px.fill(Qt.GlobalColor.transparent)
  painter=QPainter(px);self.paint(painter,px.rect(),mode,state);painter.end()
  return px
 def scaledPixmap(self,size,mode,state,scale):
  # Qt 6.7 passes physical pixels, Qt 6.8+ passes logical pixels.
  pixels=size*scale if QT_VERSION>=0x060800 else size
  px=self.pixmap(pixels,mode,state);px.setDevicePixelRatio(scale);return px

@lru_cache(maxsize=64)
def icon(k,color='#e1e3ff'):
 data=vector(f'<path d="{paths[k]}" stroke="{color}" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
 return QIcon(VectorIcon(data))

class VectorImage(QWidget):
 def __init__(self,data,w,h):
  super().__init__();self.setFixedSize(w,h);self.renderer=QSvgRenderer(data)
 def paintEvent(self,event):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  self.renderer.render(p,QRectF(self.rect()));p.end()

def logo():
 return VectorIcon(brand_svg()).pixmap(QSize(256,256),QIcon.Mode.Normal,QIcon.State.Off)
grad="""<defs>
<linearGradient id="a" x1="0" y1="0" x2=".95" y2=".95"><stop stop-color="#af9aff"/><stop offset=".47" stop-color="#7762f1"/><stop offset="1" stop-color="#3ccac8"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2="1" y2=".75"><stop stop-color="#ece9ff" stop-opacity=".68"/><stop offset=".52" stop-color="#a7beff" stop-opacity=".38"/><stop offset="1" stop-color="#60e0d6" stop-opacity=".54"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2=".3" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#cdf5ff" stop-opacity=".28"/></linearGradient>
<radialGradient id="halo"><stop stop-color="#a499ff" stop-opacity=".35"/><stop offset="1" stop-color="#7468ff" stop-opacity="0"/></radialGradient>
</defs>"""
def brand_svg():
 return vector(grad+"""<rect x="1" y="1" width="46" height="46" rx="14" fill="url(#a)" stroke="url(#edge)"/><path d="M11 20H34L26 12M37 28H14L22 36" fill="none" stroke="white" stroke-linejoin="round" stroke-linecap="round" stroke-width="3.5"/>""",48,48)
def artwork():
 return vector(grad+"""<ellipse cx="100" cy="60" rx="96" ry="58" fill="url(#halo)"/>
<g transform="rotate(-7 100 60)">
<path d="M48 87V30Q48 18 61 18H86L99 29H140Q152 29 152 42V87Z" fill="url(#a)" stroke="url(#edge)"/>
<rect x="69" y="25" width="73" height="55" rx="8" fill="#d0c8ff" transform="rotate(16 99 54)"/>
<rect x="59" y="34" width="81" height="54" rx="9" fill="#f0f3ff" transform="rotate(4 99 54)"/>
<path d="M41 48H157L148 94H51Z" fill="#443999" opacity=".66"/>
<path d="M52 45H147Q161 45 158 60L151 91Q149 102 137 102H59Q47 102 45 91L39 59Q36 45 52 45Z" fill="url(#b)" stroke="url(#edge)" stroke-width="1.5"/>
<path d="M87 75H111M103 67L111 75L103 83" fill="none" stroke="white" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>
<circle cx="27" cy="72" r="5" fill="url(#b)" stroke="url(#edge)"/><circle cx="153" cy="14" r="8" fill="url(#a)" stroke="url(#edge)"/><path d="M175 47Q175 58 185 58Q175 58 175 70Q175 58 165 58Q175 58 175 47" fill="#aff8ef"/>""",200,118)
pastel_defs="""<defs>
<linearGradient id="a" x1="0" y1="0" x2=".4" y2="1"><stop stop-color="#ffd2dc"/><stop offset=".24" stop-color="#ff98b7"/><stop offset=".87" stop-color="#f46597"/><stop offset="1" stop-color="#db5386"/></linearGradient>
<radialGradient id="b" cx=".32" cy=".15" r=".92"><stop stop-color="#f5edff"/><stop offset=".35" stop-color="#d7c2ff"/><stop offset=".87" stop-color="#ae8bea"/><stop offset="1" stop-color="#9872d6"/></radialGradient>
<radialGradient id="c" cx=".35" cy=".2" r=".87"><stop stop-color="#fffdf9"/><stop offset=".6" stop-color="#fff3ed"/><stop offset="1" stop-color="#f4b8b0"/></radialGradient>
<radialGradient id="shadow"><stop stop-color="#bd648e" stop-opacity=".33"/><stop offset="1" stop-color="#c97096" stop-opacity="0"/></radialGradient></defs>"""
def pastel_brand():
 return vector(pastel_defs+"""<rect x="1" y="1" width="46" height="46" rx="16" fill="url(#a)"/><path d="M6 14Q8 5 19 5" stroke="#ffe1ee" fill="none" stroke-width="2.7" stroke-linecap="round"/><path d="M11 20H34L26 12M37 28H14L22 36" fill="none" stroke="white" stroke-linejoin="round" stroke-linecap="round" stroke-width="4.6"/>""",48,48)
def pastel_art():
 return vector(pastel_defs+"""<ellipse cx="104" cy="108" rx="76" ry="10" fill="url(#shadow)"/>
<g transform="rotate(-6 100 63)"><path d="M42 85V36Q42 21 57 21H79Q85 21 93 30H140Q155 30 155 46V85Z" fill="url(#b)"/>
<rect x="59" y="26" width="84" height="56" rx="11" transform="rotate(14 101 55)" fill="url(#c)"/>
<path d="M49 45H149Q164 45 161 62L157 87Q155 103 139 103H61Q44 103 42 88L38 62Q35 45 49 45" fill="url(#a)"/>
<path d="M44 56Q45 50 55 50H136" fill="none" stroke="#ffdce5" stroke-width="3" stroke-linecap="round"/>
<g fill="#683955"><ellipse cx="77" cy="72" rx="4" ry="5.4"/><ellipse cx="121" cy="72" rx="4" ry="5.4"/></g>
<g fill="white"><circle cx="76" cy="70" r="1.35"/><circle cx="120" cy="70" r="1.35"/></g>
<path d="M93 76Q99 85 105 76" fill="none" stroke="#683955" stroke-width="3" stroke-linecap="round"/>
<g fill="#ffd2c4" opacity=".8"><ellipse cx="66" cy="80" rx="7" ry="4"/><ellipse cx="132" cy="80" rx="7" ry="4"/></g></g>
<circle cx="21" cy="68" r="8" fill="url(#b)"/><circle cx="158" cy="15" r="8" fill="url(#a)"/><path d="M181 32Q183 46 195 46Q183 47 181 60Q179 47 167 46Q179 44 181 32" fill="url(#b)"/>""",200,118)
def box(parent=None,vertical=False,gap=10,pad=0):
 l=(QVBoxLayout if vertical else QHBoxLayout)(parent);l.setContentsMargins(*([pad]*4));l.setSpacing(gap);return l
def label(text,style=''):
 w=QLabel(text);w.setTextFormat(Qt.TextFormat.PlainText);w.setStyleSheet(style);return w
paths.update(settings='M3 7H7M11 7H21M3 17H13M17 17H21M11 7A2 2 0 1 1 7 7A2 2 0 1 1 11 7M17 17A2 2 0 1 1 13 17A2 2 0 1 1 17 17',star="M12 2L15 8L22 9L17 14L18 21L12 18L6 21L7 14L2 9L9 8Z",phone="M7 2H17Q19 2 19 4V20Q19 22 17 22H7Q5 22 5 20V4Q5 2 7 2M10 19H14",history="M3 11A9 9 0 1 1 5 18M3 5V11H9M12 7V12L16 14",refresh="M3 11A9 9 0 0 1 19 6L21 9M21 3V9H15M21 13A9 9 0 0 1 5 18L3 15M3 21V15H9")
def motion():
 if os.environ.get('P2T_REDUCE_MOTION'):return False
 if sys.platform=='win32':
  import ctypes
  enabled=ctypes.c_int(1);ctypes.windll.user32.SystemParametersInfoW(0x1042,0,ctypes.byref(enabled),0)
  return bool(enabled.value)
 return True
class PressButton(QPushButton):
 def sizeHint(self):
  hint=super().sizeHint()
  if self.text() and not self.icon().isNull() and self.objectName()!='rail':hint.setWidth(hint.width()+6)
  return hint
 def __init__(self,text):
  super().__init__(text)
  self.zoom=1.;self.anim=QVariantAnimation(self)
  self.anim.valueChanged.connect(self.tick)
  self.pressed.connect(lambda:self.bounce(.955))
  self.released.connect(lambda:self.bounce(1.))
 def changeEvent(self,event):
  super().changeEvent(event)
  if event.type()==QEvent.Type.EnabledChange and hasattr(self,'actionIcon'):
   self.setIcon(icon(self.actionIcon,'#1c2031' if self.isEnabled() else '#d8dae6'))
 def tick(self,v):
  self.zoom=v;self.update()
 def bounce(self,v):
  if not motion():return
  self.anim.stop();self.anim.setStartValue(self.zoom);self.anim.setEndValue(v)
  self.anim.setDuration(95 if v<1 else 280)
  self.anim.setEasingCurve(QEasingCurve.Type.OutCubic if v<1 else QEasingCurve.Type.OutBack);self.anim.start()
 def paintEvent(self,e):

  opt=QStyleOptionButton();self.initStyleOption(opt)
  p=QStylePainter(self);p.translate(self.width()/2,self.height()/2);p.scale(self.zoom,self.zoom);p.translate(-self.width()/2,-self.height()/2)
  mode=self.objectName()
  keyboard=bool(opt.state & QStyle.StateFlag.State_KeyboardFocusChange) and self.hasFocus()
  opt.state &= ~QStyle.StateFlag.State_HasFocus
  active=self.isEnabled() and self.underMouse()
  rim=QColor(184,180,255,220) if keyboard else None
  if mode=='blue':
   fill=QColor('#dedfff' if self.isDown() else '#ffffff' if active else '#f6f6fc') if self.isEnabled() else QColor(12,15,30,55)
  elif mode in ('flat','win','rail'):
   fill=QColor(255,255,255,18 if active else 0)
  else:fill=QColor(255,255,255,48 if active else 27)
  if mode not in ('round','rail','flat','win','blue') and not keyboard:rim=QColor(255,255,255,42)
  if skins.current():
   if mode not in ('rail','win','flat'):skins.surface(p,self.rect(),'main' if mode=='blue' and self.isEnabled() else 'field',mode=='round',active,keyboard)
   elif active or keyboard:plate(p,self.rect(),13,QColor(128,128,128,32),QColor(skins.current().focus) if keyboard else None)
  elif light() and mode not in ('rail','win','flat'):
   colors={'blue':('#ffc3ce','#ffacbe','#fb8ea8'),'round':('#e2eaff','#c5d4fc','#9cafe7')}.get(mode,('#ffffff','#fffaf6','#ffe8e4'))
   if not self.isEnabled():colors=('#f7e6ed','#efdde8','#ead3df')
   if self.isDown():colors=colors[::-1]
   clay(p,QRectF(self.rect()).adjusted(1,1,-1,-1),colors,self.height()/2-1)
   if keyboard:plate(p,self.rect(),self.height()/2,QColor(0,0,0,0),QColor('#aa5c99'))
  else:plate(p,self.rect(),None if mode=='round' else 15 if mode=='rail' else self.height()/2,fill,rim)
  if mode=='rail':
   self.icon().paint(p,QRect(14,(self.height()-20)//2,20,20))
   p.setPen(QColor('#ffffff' if self.isChecked() else '#e1e3f4' if self.isEnabled() else '#a8aabc'))
   if skins.current():p.setPen(QColor(skins.current().ink))
   elif light():p.setPen(QColor('#94375c' if self.isChecked() else '#643f5c'))
   p.drawText(self.rect().adjusted(45,0,-3,0),Qt.AlignmentFlag.AlignVCenter,self.text().strip())
  elif self.text() and not self.icon().isNull():
   gap=9;sz=self.iconSize()
   tw=self.fontMetrics().horizontalAdvance(self.text())
   left=max(2,(self.width()-tw-sz.width()-gap)//2)
   self.icon().paint(p,QRect(left,(self.height()-sz.height())//2,sz.width(),sz.height()),Qt.AlignmentFlag.AlignCenter,QIcon.Mode.Normal if self.isEnabled() else QIcon.Mode.Disabled)
   p.setPen(QColor(skins.tint(opt.palette.color(QPalette.ColorRole.ButtonText),'sub' if not self.isEnabled() else 'on' if mode=='blue' else 'ink')))
   p.drawText(self.rect().adjusted(left+sz.width()+gap,0,-2,0),Qt.AlignmentFlag.AlignVCenter|Qt.AlignmentFlag.AlignLeft,self.text())
  else:p.drawControl(QStyle.ControlElement.CE_PushButtonLabel,opt)
  p.end()

def button(t,fn,k=None,mode=''):
 w=PressButton(t);w.setObjectName(mode);w.clicked.connect(lambda:fn());w.setCursor(Qt.CursorShape.PointingHandCursor)
 if k:
  w.setIcon(icon(k,'#1c2031' if mode=='blue' else '#f0efff'));w.setIconSize(QSize(20,20))
  if mode=='blue':w.actionIcon=k
 return w
class Glass(QWidget):
 def __init__(self,interactive=True):
  self.interactive=interactive
  super().__init__();self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground);self.setAttribute(Qt.WidgetAttribute.WA_Hover)
 def paintEvent(self,event):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  r=QRectF(self.rect()).adjusted(2,1,-2,-5)
  if skins.current():skins.surface(p,r);p.end();return
  if light():
   clay(p,r,('#fffdfc','#fff5ee','#ffe7dc'),24);p.end();return
  p.setPen(Qt.PenStyle.NoPen)
  for i in range(1,5):
   p.setBrush(QColor(0,0,0,5));p.drawRoundedRect(r.translated(0,i),22,22)
  g=QLinearGradient(r.topLeft(),r.bottomRight())
  for loc,c in [(0,'#29ffffff'),(.52,'#1affffff'),(1,'#21ffffff')]:g.setColorAt(loc,QColor(c))
  p.setBrush(g);p.setPen(QPen(QColor(255,255,255,53),1.0));p.drawRoundedRect(r,22,22)
  if getattr(self,'glow',None):
   p.setClipPath(self.clipshape(r))
   halo=QRadialGradient(QPointF(self.glow),175)
   halo.setColorAt(0,QColor(255,255,255,13));halo.setColorAt(1,QColor(255,255,255,0));p.fillRect(r,halo)
  p.end()
 def clipshape(self,r):
  path=QPainterPath();path.addRoundedRect(r,22,22);return path
 def event(self,e):
  if self.interactive and e.type() in (QEvent.Type.HoverMove,QEvent.Type.HoverLeave):
   self.glow=e.position().toPoint() if e.type()==QEvent.Type.HoverMove else None
   self.update()
  return super().event(e)
style="""
QWidget{color:#f6f7ff}
QCheckBox{spacing:12px;min-height:32px}
QCheckBox::indicator{width:18px;height:18px}
QLabel{background:transparent}
QDialog,QMessageBox,QMenu,QToolTip{background:#272938;color:#fafaff}
QMenu::item{padding:9px 22px} QMenu::item:selected{background:#52517b}
QPushButton{border:1px solid rgba(255,255,255,52);background:rgba(255,255,255,22);border-radius:19px;min-height:38px;padding:0 14px;font-size:15px;font-weight:500}
QPushButton:hover{background:rgba(255,255,255,42);border-color:rgba(255,255,255,102)}
QPushButton:pressed{background:rgba(255,255,255,14)}
QPushButton#blue{background:#f6f6fc;color:#181b27;border-radius:22px;min-height:42px;font-weight:700;padding:0 18px}
QPushButton#blue:hover{background:#fff}
QPushButton#blue:pressed{background:#dadcf4}
QPushButton:disabled,QPushButton#blue:disabled{color:#c5c9d4;background:rgba(16,20,34,55);border-color:rgba(255,255,255,25)}
QPushButton#rail{background:transparent;border:0;border-radius:15px;text-align:left;min-height:40px;padding:0 14px;color:#e1e3f4}
QPushButton#rail:checked{font-weight:bold;color:white}
QPushButton#rail:hover,QPushButton#flat:hover,QPushButton#win:hover{background:rgba(255,255,255,21)}
QPushButton#flat{border:0;background:transparent;font-size:14px;min-height:34px;padding:0 7px;color:#dbdefd}
QPushButton#flat:disabled,QPushButton#rail:disabled{color:#a8aabc}
QPushButton#round{padding:0;border-radius:22px}
QPushButton#account{min-height:34px;border-radius:17px;padding:0 12px;font-size:14px}
QPushButton#win{border:0;background:transparent;min-height:30px;border-radius:15px;padding:0}
QLineEdit{color:white;background:transparent;border:0;border-radius:14px;padding:0 13px;min-height:43px;selection-background-color:#6455cd;selection-color:white}
QLineEdit:focus{background:transparent;border:0}
QAbstractItemView{font-size:16px;outline:none;selection-color:white;selection-background-color:#534d83}
QTreeWidget,QTableView,QListWidget{background:transparent;outline:none;border:none;show-decoration-selected:1}
QTreeWidget::item,QListWidget::item{height:44px;padding:0 5px;border-bottom:1px solid rgba(255,255,255,23)}
QTreeWidget::item:hover,QTableView::item:hover,QListWidget::item:hover{background:rgba(255,255,255,15)}
QTreeWidget::item:selected,QTableView::item:selected,QListWidget::item:selected{background:rgba(156,144,255,46);color:#fff}
QHeaderView,QHeaderView::section,QTableCornerButton::section{background:transparent;border:none}
QHeaderView::section{padding:8px;border-bottom:1px solid rgba(255,255,255,50);font-size:14px;color:#d2d6ea}
QProgressBar{border:0;background:rgba(255,255,255,38);border-radius:4px;max-height:8px}
QProgressBar::chunk{border-radius:4px;background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #866cff,stop:1 #52dbef)}
QScrollBar:vertical{background:transparent;width:9px}
QScrollBar::handle:vertical{background:rgba(222,227,255,90);border-radius:4px;min-height:26px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0}
QToolTip{padding:5px;border:1px solid #56596c}
"""
pastel_style=style+"""
QWidget,QLabel{color:#5a3851}
QDialog,QMenu,QToolTip{background:#fff4ed;color:#59354e}
QMenu::item:selected{background:#ffdae6}
QPushButton,QPushButton#account,QPushButton#flat,QPushButton#win,QPushButton#round{color:#794363}
QPushButton#blue{color:#612338;background:#ffadbb}
QPushButton#blue:disabled,QPushButton:disabled{color:#997487}
QDialog QPushButton{background:#ffdeed}
QDialog QPushButton#blue{background:#df5481}
QLineEdit{color:#55364e;selection-background-color:#d96996}
QHeaderView::section{color:#925575;border-bottom:1px solid #efcfd8}
QTreeWidget::item,QListWidget::item{border-bottom:1px solid #f8dfe5}
QTreeWidget::item:hover,QTableView::item:hover,QListWidget::item:hover{background:#ffefed}
QTreeWidget::item:selected,QTableView::item:selected,QListWidget::item:selected{background:#ffe0ed;color:#693551}
QProgressBar{background:#ffdae8}QProgressBar::chunk{background:#fb80ac}
QScrollBar::handle:vertical{background:#efb5cc}
"""
def size(n):
 for unit in ['B','KiB','MiB','GiB','TiB']:
  if n<1024:return f'{n:.2f} {unit}'
  n/=1024
 return f'{n:.2f} PiB'
def tree(cols):
 t=QTreeWidget();t.setFont(QApplication.font());t.setIconSize(QSize(20,20));t.setHeaderLabels(cols);t.setUniformRowHeights(True);t.setIndentation(22)
 t.header().setStretchLastSection(False);t.header().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch)
 t.setColumnWidth(1,130);t.setColumnWidth(2,135);t.setAnimated(True)
 return t
C=Qt.CheckState
R=Qt.ItemDataRole.UserRole
class SearchField(Field):
 def __init__(self):
  super().__init__()
  self.resetButton=QToolButton(self)
  self.resetButton.setIcon(icon('close'))
  self.resetButton.setFixedSize(22,22)
  self.resetButton.setToolTip('清空此输入框')
  self.resetButton.setCursor(Qt.CursorShape.PointingHandCursor)
  self.resetButton.setStyleSheet('QToolButton{border:0;background:transparent;border-radius:10px}QToolButton:hover{background:#5d6078}')
  self.resetButton.hide()
  self.resetButton.clicked.connect(self.clear)
  self.textChanged.connect(lambda t:self.resetButton.setVisible(bool(t)))
 def resizeEvent(self,e):
  super().resizeEvent(e)
  self.resetButton.move(self.width()-29,(self.height()-22)//2)
 def paintEvent(self,event):
  super().paintEvent(event)
  painter=QPainter(self)
  painter.setRenderHint(QPainter.RenderHint.Antialiasing)
  painter.translate(17.0,self.height()/2.0)
  painter.setPen(QPen(QColor(skins.tint('#986186','ink') if light() else '#d6dcf0'),1.55,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
  if self.objectName()=='exclude':
   painter.drawEllipse(QPointF(0,0),6,6);painter.drawLine(QPointF(-3,0),QPointF(3,0));painter.end();return
  painter.drawEllipse(QPointF(-1.7,-1.7),5.0,5.0)
  painter.drawLine(QPointF(1.84,1.84),QPointF(6.7,6.7))
  painter.end()

from collections import deque
import unicodedata
def norm(s):
 return unicodedata.normalize('NFKC',s).casefold().strip()

class Hits(QAbstractTableModel):
 def __init__(self,owner):
  super().__init__(owner);self.ui=owner;self.items=[];self.checked=set()
  self.icons=[icon('file','#a5dbf4'),icon('folder','#c1b8ff')]
 def rowCount(self,parent=QModelIndex()):return 0 if parent.isValid() else len(self.items)
 def columnCount(self,parent=QModelIndex()):return 4
 def headerData(self,i,o,r):
  if r==Qt.ItemDataRole.DisplayRole and o==Qt.Orientation.Horizontal:return ('名称','所在目录','类型','大小')[i]
 def flags(self,index):
  f=super().flags(index)
  return f|Qt.ItemFlag.ItemIsUserCheckable if index.column()==0 else f
 def data(self,index,role):
  if not index.isValid() or index.row()>=len(self.items):return None
  f,path,parents=self.items[index.row()];k=index.column();d=f['folder']
  if role==Qt.ItemDataRole.DisplayRole:return (f['name'],path,'文件夹' if d else '文件','—' if d else size(f['size']))[k]
  if role==Qt.ItemDataRole.ToolTipRole:return path.rstrip('/')+'/'+f['name']
  if not k:
   if role==Qt.ItemDataRole.DecorationRole:return self.icons[int(d)]
   if role==Qt.ItemDataRole.CheckStateRole:return C.Checked if f['id'] in self.checked else C.Unchecked
 def setData(self,index,value,role):
  if role!=Qt.ItemDataRole.CheckStateRole or not index.isValid():return False
  key=self.items[index.row()][0]['id']
  if value in (C.Checked,C.Checked.value):self.checked.add(key)
  else:self.checked.discard(key)
  self.dataChanged.emit(index,index,[role]);self.ui.count();return True
 def select(self,on):
  self.checked={f['id'] for f,_,_ in self.items} if on else set()
  if self.items:self.dataChanged.emit(self.index(0,0),self.index(len(self.items)-1,0),[Qt.ItemDataRole.CheckStateRole])
  self.ui.count()
 def choices(self):
  if not self.checked:return []
  return [f for f,_,parents in self.items if f['id'] in self.checked and self.checked.isdisjoint(parents)]
 def reset_items(self,items):
  self.beginResetModel();self.items=items;self.checked.clear();self.endResetModel()
 def append(self,items):
  if not items:return
  n=len(self.items);self.beginInsertRows(QModelIndex(),n,n+len(items)-1);self.items.extend(items);self.endInsertRows()

from concurrent.futures import ThreadPoolExecutor
from queue import Queue,Empty

import search_index as si
def scan(share,roots,stop,publish):
 return si.indexed(scan_live,share,roots,stop,publish)
def scan_live(share,roots,stop,publish):
 pending=deque();visited=set();batch=[];done=0;errors=[];last=time.monotonic()
 events=Queue();active=0;halt=threading.Event()
 def cancelled():return stop() or halt.is_set()
 def collect(children,path,parents):
  for f in children:
   if f['id'] in visited:continue
   visited.add(f['id']);batch.append((f,path,parents))
   if f['folder']:pending.append((f['id'],path.rstrip('/')+'/'+f['name'],parents+(f['id'],)))
 def flush():
  nonlocal last,batch
  publish(batch,done,len(pending)+active,len(errors));batch=[];last=time.monotonic()
 def read(key,path,parents):
  def emit(rows):events.put((path,parents,rows,None))
  error=None
  try:
   if hasattr(share,'pages'):share.pages(key,emit,cancelled)
   else:emit(share.ls(key))
  except Exception as e:
   error=e
   if isinstance(e,RateLimit):halt.set()
  finally:events.put((path,parents,None,error))
 collect(roots,'/',());flush()
 first=True
 with ThreadPoolExecutor(max_workers=4) as pool:
  while active or (pending and not cancelled()):
   while pending and active<4 and not cancelled():
    pool.submit(read,*pending.popleft());active+=1
   if not active:break
   try:path,parents,rows,error=events.get(timeout=.08)
   except Empty:
    if batch:flush()
    continue
   if rows is None:
    active-=1
    if error:
     if not cancelled() or isinstance(error,RateLimit):errors.append(path)
    else:done+=1
   elif not stop():collect(rows,path,parents)
   if (first and batch) or time.monotonic()-last>.1 or len(batch)>=1200:
    flush();first=False
 flush()
 if halt.is_set():errors.insert(0,'请求过于频繁，请稍后继续扫描')
 return cancelled(),errors

class ChoiceRows(QStyledItemDelegate):
 def sizeHint(self,option,index):return QSize(132,36)
 def paint(self,p,option,index):
  p.save();p.setRenderHint(QPainter.RenderHint.Antialiasing)
  r=option.rect;theme=QApplication.instance().property('look')
  accent=QColor(skins.tint('#ae3365' if light() else '#cec5ff','focus'))
  checked=index.row()==self.parent().property('chosen')
  hot=bool(option.state & (QStyle.StateFlag.State_MouseOver|QStyle.StateFlag.State_Selected))
  if checked or hot:
   fill=QColor(accent if light() or checked else QColor('white'))
   fill.setAlpha((36 if hot else 24) if light() else (52 if checked else 25))
   plate(p,r,11,fill)
  ink=QColor(skins.current().ink if skins.current() else '#603c53' if light() else '#f6f6ff')
  p.setPen(accent if checked else ink)
  font=QFont(option.font);font.setPixelSize(14);font.setWeight(QFont.Weight.DemiBold if checked else QFont.Weight.Normal);p.setFont(font)
  area=r.adjusted(13,0,-34,0)
  p.drawText(area,Qt.AlignmentFlag.AlignVCenter,p.fontMetrics().elidedText(index.data(),Qt.TextElideMode.ElideRight,area.width()))
  if checked:
   x=r.right()-19;y=r.center().y()+.5
   p.setPen(QPen(accent,1.9,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
   p.drawPolyline(QPolygonF([QPointF(x-5,y),QPointF(x-1,y+4),QPointF(x+6,y-4)]))
  p.restore()

class ChoicePopup(QWidget):
 def __init__(self,combo):
  super().__init__(combo,Qt.WindowType.Popup|Qt.WindowType.FramelessWindowHint|Qt.WindowType.NoDropShadowWindowHint)
  self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
  self.combo=combo
  view=self.view=QListWidget(self)
  view.setStyleSheet('QListWidget{background:transparent;border:0;padding:0;outline:none} QScrollBar:vertical{width:5px;background:transparent} QScrollBar::handle:vertical{background:rgba(150,150,160,140);border-radius:2px;min-height:18px}')
  view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
  view.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
  view.setMouseTracking(True);view.setProperty('chosen',combo.currentIndex())
  view.setItemDelegate(ChoiceRows(view))
  labels=[combo.itemText(i) for i in range(combo.count())]
  view.addItems(labels)
  for i,t in enumerate(labels):view.item(i).setToolTip(t)
  view.setCurrentRow(combo.currentIndex())
  view.itemClicked.connect(self.choose);view.itemActivated.connect(self.choose)
  self.setFocusProxy(view)
  pt=combo.mapToGlobal(QPoint(0,0));screen=combo.screen().availableGeometry()
  below=pt.y()+combo.height()+5
  down=screen.bottom()-below-4;up=pt.y()-screen.top()-9
  height=min(16+36*len(labels),376,max(down,up))
  width=max(158,min(320,68+max(combo.fontMetrics().horizontalAdvance(t) for t in labels)))
  x=max(screen.left()+4,min(pt.x(),screen.right()-width-4))
  y=below if down>=height else pt.y()-height-5
  self.setGeometry(x,y,width,height);view.setGeometry(8,8,width-16,height-16)
 def paintEvent(self,event):
  from menus import surface
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing);surface(p,self.rect());p.end()
 def choose(self,item):
  if not self.isVisible():return
  i=self.view.row(item);self.hide()
  self.combo.setCurrentIndex(i);self.combo.activated.emit(i)
 def hideEvent(self,e):
  self.combo.popupWindow=None
  QComboBox.hidePopup(self.combo)
  self.combo.update();super().hideEvent(e);self.deleteLater()

class FilterMenu(QComboBox):
 popupWindow=None
 def showPopup(self):
  if not self.count() or self.popupWindow:return
  win=self.popupWindow=ChoicePopup(self)
  win.show();win.view.setFocus();win.view.scrollToItem(win.view.currentItem());self.update()
 def hidePopup(self):
  if self.popupWindow:self.popupWindow.hide()
  else:super().hidePopup()
 def paintEvent(self,e):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  if skins.current():skins.surface(p,self.rect(),'field',focus=self.hasFocus())
  elif light():clay(p,QRectF(self.rect()).adjusted(1,1,-1,-1),('#f0f3ff','#d4defe','#b6c6f1'),17)
  else:plate(p,self.rect(),17,QColor(255,255,255,40 if self.underMouse() else 22),QColor(255,255,255,42));p.setBrush(Qt.BrushStyle.NoBrush);p.setPen(Qt.PenStyle.NoPen)
  p.setPen(QColor(skins.tint('#5e3c72','ink') if light() else '#f3f3ff'));p.drawText(self.rect().adjusted(14,0,-22,0),Qt.AlignmentFlag.AlignVCenter,self.fontMetrics().elidedText(self.currentText(),Qt.TextElideMode.ElideRight,self.width()-40))
  p.setPen(QPen(QColor(skins.tint('#674566','ink') if light() else '#e5e8f9'),1.7,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
  if self.popupWindow:p.translate(0,36);p.scale(1,-1)
  p.drawPolyline(QPolygonF([QPointF(90,16),QPointF(95,21),QPointF(100,16)]));p.end()

class ThemeChoice(QPushButton):
 def __init__(self,key,title,trigger=False):
  super().__init__(title);self.key=key;self.trigger=trigger
  self.setObjectName('account');self.setFixedHeight(40 if trigger else 48)
  self.setCursor(Qt.CursorShape.PointingHandCursor)
  self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
  self.setAccessibleName('切换主题' if trigger else title)
 def paintEvent(self,event):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  w=self.width();y=self.height()/2;active=self.isChecked()
  hot=self.underMouse() or self.isDown()
  keyboard=self.hasFocus() and self.testAttribute(Qt.WidgetAttribute.WA_KeyboardFocusChange)
  accent=QColor(skins.tint('#cb467d','focus') if light() else '#a99aff')
  if self.trigger:
   if skins.current():skins.surface(p,self.rect(),'field')
   elif light():clay(p,QRectF(self.rect()).adjusted(1,1,-1,-1),('#fff','#fff9f3','#ffe6e3'),19)
   else:plate(p,self.rect(),20,QColor(255,255,255,43 if hot else 24),QColor(255,255,255,42))
  elif active or hot:
   if skins.current():skins.surface(p,self.rect(),"selected")
   else:plate(p,self.rect(),13,QColor(241,110,161,49 if active else 21) if light() else QColor(166,159,255,50 if active else 21))
  if keyboard:plate(p,self.rect(),19 if self.trigger else 13,QColor(0,0,0,0),accent)
  x=24 if self.trigger else 22
  g=QLinearGradient(x-9,y-10,x+10,y+10)
  colors=('#ffdbd1','#ff80a8','#b895fc') if self.key=='clay' else ('#9787ff','#413d77','#3fe7bb')
  if self.key in skins.skins:
   sw=skins.skins[self.key];colors=(sw.main,sw.accent,sw.selected)
  for t,c in zip((0,.48,1),colors):g.setColorAt(t,QColor(c))
  p.setBrush(g);p.setPen(QPen(QColor(255,255,255,126),.9))
  p.drawEllipse(QPointF(x,y),10.5,10.5)
  p.setPen(QColor(skins.tint('#663d56','ink') if light() else '#f5f5ff'))
  f=self.font();f.setPixelSize(15);f.setWeight(QFont.Weight.DemiBold if active else QFont.Weight.Normal);p.setFont(f)
  p.drawText(QRectF(x+20,0,w-x-52,2*y),Qt.AlignmentFlag.AlignVCenter,self.text())
  if self.trigger:
   k=-1 if self.property('expanded') else 1
   p.setPen(QPen(p.pen().color(),1.6,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
   p.drawPolyline(QPolygonF([QPointF(w-28,y-2*k),QPointF(w-23,y+2*k),QPointF(w-18,y-2*k)]))
  elif active:
   p.setBrush(accent);p.setPen(Qt.PenStyle.NoPen);p.drawEllipse(QPointF(w-21,y),8.5,8.5)
   p.setPen(QPen(QColor('white' if light() else '#222139'),1.85,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap,Qt.PenJoinStyle.RoundJoin))
   p.drawPolyline(QPolygonF([QPointF(w-25,y),QPointF(w-22,y+3),QPointF(w-17,y-3)]))
  p.end()

class ThemePicker(QFrame):
 def __init__(self,host):
  super().__init__(host,Qt.WindowType.Popup|Qt.WindowType.FramelessWindowHint|Qt.WindowType.NoDropShadowWindowHint)
  self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
  self.setAttribute(Qt.WidgetAttribute.WA_NoMouseReplay)
  self.host=host;self.options=[]
  self.setAccessibleName('界面主题')
  layout=box(self,True,3,15)
  for key,title in THEMES.items():
   b=ThemeChoice(key,title);b.setCheckable(True);b.setChecked(key==host.theme)
   b.clicked.connect(lambda checked,k=key:self.select(k));layout.addWidget(b);self.options.append(b)
  self.setFixedSize(host.themeButton.width()+14,27+51*len(THEMES))
 def showPicker(self):
  b=self.host.themeButton
  pos=b.mapToGlobal(QPoint(-7,-self.height()))
  bounds=b.screen().availableGeometry()
  pos.setY(max(bounds.top(),min(pos.y(),bounds.bottom()-self.height()+1)))
  pos.setX(max(bounds.left(),min(pos.x(),bounds.right()-self.width()+1)))
  self.move(pos);b.setProperty('expanded',True);b.update();self.show()
  next(o for o in self.options if o.isChecked()).setFocus(Qt.FocusReason.PopupFocusReason)
 def select(self,key):
  self.close()
  if key!=self.host.theme:self.host.set_theme(key)
 def hideEvent(self,event):
  self.host.themeButton.setProperty('expanded',False);self.host.themeButton.update()
  super().hideEvent(event);self.deleteLater()
 def keyPressEvent(self,e):
  if e.key()==Qt.Key.Key_Escape:self.close()
  elif e.key() in (Qt.Key.Key_Up,Qt.Key.Key_Down):
   i=next((i for i,o in enumerate(self.options) if o.hasFocus()),0)
   self.options[(i+(1 if e.key()==Qt.Key.Key_Down else -1))%len(self.options)].setFocus(Qt.FocusReason.TabFocusReason)
  elif e.key() in (Qt.Key.Key_Enter,Qt.Key.Key_Return):
   for b in self.options:
    if b.hasFocus():self.select(b.key);return
  else:super().keyPressEvent(e)
 def paintEvent(self,event):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  r=QRectF(self.rect()).adjusted(7,7,-7,-7)
  p.setPen(Qt.PenStyle.NoPen)
  for i in range(6):
   p.setBrush(QColor(132,53,90,7) if light() else QColor(0,0,0,11));p.drawRoundedRect(r.adjusted(-i,-i+1,i,i+1),19+i,19+i)
  if skins.current():skins.surface(p,r)
  elif light():clay(p,r,('#fffdfb','#fff5ef','#ffe5dc'),19)
  else:
   g=QLinearGradient(r.topLeft(),r.bottomRight())
   for t,c in [(0,'#444466'),(.58,'#303344'),(1,'#293d42')]:g.setColorAt(t,QColor(c))
   plate(p,r,19,g,QColor(255,255,255,49))
  p.end()

class Main(Features,QWidget):
 invoke=pyqtSignal(object)
 def __init__(self):
  super().__init__()
  self.work=None;self.batch=uuid.uuid4().hex;self.transferring=False;self.mobile=None
  self.files=self.folders=0;self.favs=Favorites();self.bg=threading.Event();self.preloading=False
  self.update_status='检查更新';self.checking=False;self.new_version=''
  self.busy=False;self.stop=threading.Event();self.rows=[];self.share=None;self.waitclose=False;self.loaded=set()
  self.invoke.connect(lambda fn:fn(),Qt.ConnectionType.QueuedConnection)
  self.setWindowFlag(Qt.WindowType.FramelessWindowHint,True)
  self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
  self.setMouseTracking(True)
  self.setWindowTitle('PikPak2Thunder');self.setWindowIcon(QIcon(logo()))
  self.setMinimumSize(960,610);self.resize(1140,800)
  screen=self.screen().availableGeometry();self.resize(min(1140,screen.width()-28),min(800,screen.height()-48))
  body=box(self,gap=0);body.setContentsMargins(17,17,17,14)
  sidebar=Glass();sidebar.setFixedWidth(210);body.addWidget(sidebar)
  side=box(sidebar,True,3);side.setContentsMargins(13,18,13,18)
  brand=box(gap=8);self.logoImage=VectorImage(brand_svg(),34,34);brand.addWidget(self.logoImage)
  brand.addWidget(label('PikPak2Thunder','font-size:16px;font-weight:700;'));side.addLayout(brand);side.addSpacing(12)
  side.addWidget(label('    资料库','color:#d1d4ed;font-size:13px;font-weight:bold'));side.addSpacing(3)
  self.tabs=[];self.pill=Selection(sidebar);self.pill.lower();self.pill.setGeometry(13,105,184,44);self.pill.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
  self.slide=QPropertyAnimation(self.pill,b'geometry',self);self.slide.setDuration(310);self.slide.setEasingCurve(QEasingCurve.Type.OutBack)
  for j,(name,key) in enumerate([('分享目录','folder'),('转存结果','history')]):
   b=button('  '+name,lambda i=j:self.tab(i),key,'rail');b.setCheckable(True);self.tabs.append(b);side.addWidget(b)
  side.addWidget(button('  我的收藏',self.bookmarks,'star','rail'))
  self.jobsBtn=button('  任务队列',self.queue_dialog,'list','rail');side.addWidget(self.jobsBtn)
  side.addStretch()
  side.addWidget(button('  设置中心',self.settings,'settings','rail'))
  self.net=label('    自动代理','color:#d1d6ee;font-size:13px');side.addWidget(self.net)
  self.movebtn=button('  授权迁移',self.migrate,'shield','rail')
  self.managebtn=button('  OpenList',self.manage,'out','rail')
  self.versionBtn=button('  检查更新',lambda:self.check_update(True),'refresh','rail')
  for btn in [button('  手机访问',lambda:self.mobile and self.mobile.dialog(),'phone','rail'),self.movebtn,self.managebtn,self.versionBtn]:side.addWidget(btn)
  side.addSpacing(4)
  self.themeButton=ThemeChoice('aurora','极光玻璃',True);self.themeButton.clicked.connect(self.choose_theme)
  self.themeButton.setToolTip('更换界面主题 · 基于 v'+VERSION);side.addWidget(self.themeButton)
  body.addSpacing(12);panel=Glass(False);body.addWidget(panel,1)
  l=box(panel,True,16);l.setContentsMargins(23,18,23,19)
  h=box(gap=6);l.addLayout(h)
  self.heading=label('分享目录','font-size:28px;font-weight:700;');h.addWidget(self.heading);h.addStretch()
  self.account=button('迅雷 · 未连接',self.account_refresh,'person','account')
  self.account.setToolTip('点击刷新迅雷连接状态');h.addWidget(self.account);h.addSpacing(10)
  for k,title,fn in [('min','最小化',self.showMinimized),('max','最大化',self.toggle_max),('close','关闭',self.close_window)]:
   b=button('',fn,k,'win');b.setFixedSize(30,30);b.setToolTip(title);b.setAccessibleName(title);h.addWidget(b)
   if k=='max':self.maxbtn=b
  self.form=QWidget();l.addWidget(self.form);v=box(self.form,True,10)
  self.link=Field();self.link.setClearButtonEnabled(True);self.link.setPlaceholderText('粘贴 PikPak 分享链接')
  self.link.addAction(icon('link'),QLineEdit.ActionPosition.LeadingPosition)
  self.link.returnPressed.connect(self.load)
  self.parse=button('解析链接',self.load,'next','blue')
  row=box(gap=9);v.addLayout(row);row.addWidget(self.link,1)
  star=button('',self.bookmarks,'star','round');star.setToolTip('收藏当前链接或打开收藏');star.setAccessibleName('收藏');star.setFixedSize(44,44)
  row.addWidget(star);row.addWidget(self.parse)
  self.dst=Field('/稍后看/单个文件');self.dst.setToolTip('单个文件路径，缺少的文件夹自动创建')
  self.browse=button('选择目录',self.pick,'folder','flat')
  self.custom=Field();self.custom.setPlaceholderText('优先保存到此目录');self.custom.setClearButtonEnabled(True)
  self.custom.setToolTip('填写后文件和文件夹均保存到此处，单选一个文件夹时改名。留空沿用默认规则。')
  row=box(gap=7);v.addLayout(row)
  for title,field in [('默认文件路径',self.dst),('优先  /稍后看/',self.custom)]:
   row.addWidget(label(title,'color:#e0e2ed;font-size:14px'));row.addWidget(field,1)
   field.setStyleSheet('min-height:36px;font-size:14px;border-radius:15px')
   if field is self.dst:row.addWidget(self.browse);row.addSpacing(6)
  self.askNames=QCheckBox('转存前改名');row.addWidget(self.askNames)
  self.askNames.setToolTip('被拒的目录名会自动替换，无需勾选。勾选后可预先编辑名称。单选文件夹时替换优先路径末级。')
  v=l
  row=box(gap=7);v.addLayout(row)
  self.subhead=label('浏览','font-size:18px;font-weight:bold');row.addWidget(self.subhead);row.addStretch()
  self.types=FilterMenu();self.types.addItems(KINDS);self.types.setFixedSize(116,36)
  self.types.setStyleSheet('QComboBox{font-size:14px} QComboBox QAbstractItemView{background:#2c2e41;color:#fff;padding:4px;selection-background-color:#544e87}')
  self.types.setToolTip('筛选整个分享。重复副本为相同 GCID 和大小的第二份及之后的文件')
  self.kind=KINDS[0];self.types.currentIndexChanged.connect(self.filter);row.addWidget(self.types)
  self.sorter=FilterMenu();self.sorter.setFixedSize(116,36);self.sorter.addItems(SORTS);self.sorter.setFixedWidth(116);self.sorter.setToolTip('文件排序，文件夹优先');row.addWidget(self.sorter)
  self.modeBox=FilterMenu();self.modeBox.setFixedSize(116,36);self.modeBox.addItems(['全部匹配','任一匹配']);row.addWidget(self.modeBox)
  self.modeBox.setToolTip('多个搜索词同时命中，或命中其中任意一个。排除词始终命中任一即排除。')
  self.bounds=None;self.range_input=('','',0);self.any_word=False;self.last_bounds=None
  self.sizeBtn=button('文件大小',self.size_dialog,None,'flat');row.addWidget(self.sizeBtn)
  self.outcome=FilterMenu();self.outcome.setFixedSize(116,36);self.outcome.addItems(['全部结果','成功','失败','跳过','未提交','未命中','待确认']);row.addWidget(self.outcome)
  self.find=SearchField();self.find.setPlaceholderText('名称需包含全部关键词')
  self.exclude=SearchField();self.exclude.setObjectName('exclude');self.excluded=()
  self.exclude.setPlaceholderText('文件名或上级目录，任一词匹配')
  self.exclude.setToolTip('空格或逗号分隔。命中任意一词即排除，整夹转存也会跳过这些文件和子目录。')
  self.find.setAccessibleName('搜索关键词');self.exclude.setAccessibleName('排除关键词')
  self.find.setMinimumWidth(125);self.find.setStyleSheet('min-height:36px;border-radius:18px;font-size:14px;padding-left:32px;padding-right:29px;')
  self.find.textChanged.connect(self.filter)
  self.exclude.setStyleSheet(self.find.styleSheet());self.exclude.textChanged.connect(self.filter)
  self.all=button('全选',lambda:self.setall(True),None,'flat');self.none=button('清空',lambda:self.setall(False),None,'flat')
  self.erase=button('清空记录',self.clear_results,'trash');self.erase.setToolTip('清除本次列表，保留任务队列，保留网盘文件和已导出的加密文件')
  self.again=button("重试失败及未处理",self.retry_batch)
  self.export=button('加密导出',self.save,'export');self.export.setToolTip('使用 Windows DPAPI 加密，仅当前 Windows 用户可解密。请勿分享。')
  for b in [self.all,self.none,self.again,self.erase,self.export]:row.addWidget(b)
  self.searchBar=QWidget();searchRow=box(self.searchBar,gap=9);v.addWidget(self.searchBar)
  for title,field in [('搜索',self.find),('排除',self.exclude)]:
   searchRow.addWidget(label(title,'color:#e0e2ed;font-size:14px'));searchRow.addWidget(field,1)
  self.wordsBtn=button('词库',self.word_dialog,None,'flat');searchRow.addWidget(self.wordsBtn)
  self.modeBox.currentIndexChanged.connect(self.filter)
  self.pretty_size=size;self.metrics=dict(ok=0,failed=0,skip=0,pending=0,bytes=0);self.lifetime=dict(ok=0,bytes=0)
  self.metricsTimer=QTimer(self);self.metricsTimer.setSingleShot(True);self.metricsTimer.timeout.connect(self.update_stats)
  self.statsBox=QWidget();sr=box(self.statsBox);v.addWidget(self.statsBox);lines=box(vertical=True,gap=4);sr.addLayout(lines,1)
  self.statsLine=label('','font-size:14px;font-weight:600');self.volumeLine=label('','font-size:13px')
  lines.addWidget(self.statsLine);lines.addWidget(self.volumeLine)
  self.statsBox.setToolTip('成功率 = 成功文件 ÷（成功文件 + 失败项）。跳过、未处理和已创建目录不参与计算。累计只统计新校验成功的文件。')
  sr.addWidget(button('清零累计',self.reset_totals,None,'flat'))
  self.stack=QStackedWidget();v.addWidget(self.stack,1)
  self.fade=QVariantAnimation(self);self.fade.setDuration(240);self.fade.setStartValue(0.2);self.fade.setEndValue(1.)
  self.fade.setEasingCurve(QEasingCurve.Type.OutCubic)
  self.fade.valueChanged.connect(lambda x:self.stack.graphicsEffect().setOpacity(x) if self.stack.graphicsEffect() else None)
  self.fade.finished.connect(lambda:self.stack.setGraphicsEffect(None))
  self.src=tree(['名称','类型','大小']);self.log=tree(['名称','大小','状态']);self.log.setRootIsDecorated(False);self.log.setColumnWidth(2,315)
  self.src.itemExpanded.connect(self.expand);self.src.itemChanged.connect(self.changed)
  self.stack.addWidget(self.src);self.stack.addWidget(self.log)
  self.blank=QWidget();v=box(self.blank,True,5);v.setContentsMargins(0,0,0,6);v.addStretch()
  self.art=VectorImage(artwork(),200,118)
  self.cta=button('从剪贴板解析',self.paste,'clip')
  self.title=label('从分享链接开始','font-size:18px;font-weight:700')
  self.hint=label('解析后可勾选单个文件或整个文件夹','color:#d2d5e7;font-size:14px')
  for w in [self.art,self.title,self.hint,self.cta]:
   if w==self.cta:v.addSpacing(7)
   v.addWidget(w,0,Qt.AlignmentFlag.AlignHCenter)
  v.addStretch();self.stack.addWidget(self.blank)
  foot=Glass();l.addWidget(foot)
  r=box(foot,gap=12);r.setContentsMargins(22,14,20,19)
  sub=box(vertical=True,gap=5);r.addLayout(sub,1)
  self.summary=label('已选 0 项','font-size:15px;font-weight:bold')
  self.msg=label('仅尝试 GCID 秒传，未命中时不下载原文件','font-size:14px;color:#dbe0ef')
  self.msg.setMinimumWidth(0);self.msg.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Preferred)
  self.progress=QProgressBar();self.progress.setTextVisible(False);self.progress.hide()
  for w in (self.summary,self.msg,self.progress):sub.addWidget(w)
  self.halt=button('停止',self.cancel,'stop')
  self.addBtn=button('加入队列',self.enqueue,None,'flat');r.addWidget(self.addBtn)
  self.start=button('批量秒传',self.begin,'bolt','blue');self.start.setFixedSize(164,46)
  r.addWidget(self.halt);r.addWidget(self.start)
  self.preloadBtn=button('预加载',self.toggle_bg,None,'flat');r.insertWidget(1,self.preloadBtn);self.preloadBtn.hide()
  self.setup_search();self.tab(0);self.lock(False)
  self.prefs=QSettings(str(HOME.parent/'appearance.ini'),QSettings.Format.IniFormat)
  try:self.lifetime=dict(ok=int(self.prefs.value('verifiedCount',0)),bytes=int(self.prefs.value('verifiedBytes',0)))
  except (ValueError,TypeError):pass
  self.update_stats()
  self.setup_features()
  from covers import CoverDelegate
  for view in (self.src,self.view):
   view.covers=CoverDelegate(self,view)
   view.setItemDelegateForColumn(0,view.covers)
  self.set_theme(self.prefs.value('theme','aurora'),False)
 def choose_theme(self):
  self.picker=ThemePicker(self);self.picker.showPicker()
 def set_theme(self,key,save=True):
  self.theme=key if key in THEMES else 'aurora';pastel=self.theme not in ('aurora','finance')
  if save:
   self.prefs.setValue('theme',self.theme);self.prefs.sync()
  a=QApplication.instance()
  self.setUpdatesEnabled(False);a.setProperty('clay',pastel);a.setProperty('look',self.theme)
  css=pastel_style if pastel else style
  css+=skins.css()
  dense=self.pref('dense')
  css+='QTreeWidget::item,QListWidget::item{height:'+('29' if dense else '44')+'px} QComboBox{padding:5px;border:1px solid #8986a0;border-radius:10px} QComboBox QAbstractItemView{background:'+('#fff6ef;color:#43304e' if pastel else '#282b40;color:#fff')+'}'
  a.setStyleSheet(css);self.view.verticalHeader().setDefaultSectionSize(30 if dense else 40)

  self.setWindowTitle('PikPak2Thunder v'+VERSION+'  ·  '+THEMES[self.theme])
  self.themeButton.key=self.theme;self.themeButton.setText(THEMES[self.theme])
  self.logoImage.renderer.load(pastel_brand() if self.theme=='clay' else skins.svg(brand_svg()))
  self.art.renderer.load(pastel_art() if self.theme=='clay' else skins.svg(artwork()))
  self.setWindowIcon(QIcon(VectorIcon(pastel_brand() if self.theme=='clay' else skins.svg(brand_svg()))))
  for widget in self.findChildren(QLabel):
   if 'color:' in widget.styleSheet():
    if not hasattr(widget,'originalStyle'):widget.originalStyle=widget.styleSheet()
    widget.setStyleSheet(re.sub(r'color:#[0-9a-fA-F]{6}','color:'+skins.tint('#80516d','sub'),widget.originalStyle) if pastel or skins.current() else widget.originalStyle)
  for widget in self.findChildren(Glass)+[self.pill,self.types]+[b for b in self.findChildren(PressButton) if b.objectName() in ('blue','account','round','')]:
   if self.theme=='clay':soft_shadow(widget,'#45b46485',15,4)
   else:widget.setGraphicsEffect(None)
  self.types.setStyleSheet('QComboBox{font-size:14px} QComboBox QAbstractItemView{background:#fff7f6;color:#64385a;padding:4px;selection-background-color:#ffdae6}' if pastel else 'QComboBox{font-size:14px} QComboBox QAbstractItemView{background:#2c2e41;color:#fff;padding:4px;selection-background-color:#544e87}')
  self.modeBox.setStyleSheet(self.types.styleSheet());self.outcome.setStyleSheet(self.types.styleSheet());self.sorter.setStyleSheet(self.types.styleSheet())
  self.view.setStyleSheet('QTableView::item{padding:4px;border-bottom:1px solid '+(skins.tint('#f5dfe5','field') if pastel else 'rgba(255,255,255,23)')+'}')
  for i in range(self.log.topLevelItemCount()):self.tint(self.log.topLevelItem(i))
  for field in (self.find,self.exclude,self.dst,self.custom,self.link):
   pal=field.palette();pal.setColor(QPalette.ColorRole.PlaceholderText,QColor(skins.tint('#926580','sub') if pastel else '#c3c5d6'));field.setPalette(pal)
  self.setUpdatesEnabled(True);self.update()
 def tint(self,item):
  ok=item.text(2) in ('已校验','已存在','重复已跳过','目录已就绪')
  item.setForeground(2,QColor(('#705887' if ok else '#b34469') if light() else ('#a2f2e1' if ok else '#ffd3b1')))
 def resizeEvent(self,e):
  if hasattr(self,'tabs'):QTimer.singleShot(0,lambda:self.position_pill(False))
  if hasattr(self,'art'):self.art.setVisible(self.height()>=705)
 def bookmarks(self):
  try:items=self.favs.edit()
  except Problem as e:self.status(str(e));return
  dlg=Panel(self);dlg.setWindowTitle('我的收藏');dlg.resize(610,456)
  layout=box(dlg,True,10,18);group=FilterMenu();group.setFixedSize(116,36);group.setStyleSheet(self.types.styleSheet());layout.addWidget(group)
  lst=QListWidget();layout.addWidget(lst)
  layout.addWidget(label('在全部分组中拖动排序。双击打开分享。'))
  def split(title):
   parts=title.split(' › ',1)
   return parts if len(parts)==2 else ('未分组',title)
  def draw():
   lst.clear();idx=group.currentIndex()
   lst.setDragDropMode(QAbstractItemView.DragDropMode.NoDragDrop if idx else QAbstractItemView.DragDropMode.InternalMove)
   for url,title in items.items():
    if idx and split(title)[0]!=group.currentText():continue
    i=QListWidgetItem(title);i.setToolTip(url);i.setData(R,url);lst.addItem(i)
  def refresh():
   group.blockSignals(True);group.clear();group.addItem('全部分组');group.addItems(list(dict.fromkeys(split(t)[0] for t in items.values())));group.blockSignals(False);draw()
  def moved(*args):
   nonlocal items
   try:items=self.favs.edit('order',[lst.item(j).data(R) for j in range(lst.count())])
   except Problem as e:message(dlg,'收藏',str(e));refresh()
  group.currentIndexChanged.connect(draw);lst.model().rowsMoved.connect(moved)
  def edit(op):
   nonlocal items
   item=lst.currentItem()
   if op!='save' and not item:return
   url=self.link.text() if op=='save' else item.data(R)
   if op=='open':
    if self.busy:return
    dlg.accept();self.link.setText(url);self.load();return
   g,n=split(items.get(url,''))
   if op=='group':
    g,ok=TextDialog.getText(dlg,'移动到分组','填写新分组或已有分组，留空取消分组',text=g if g!='未分组' else '')
    if not ok:return
   elif op in ('save','rename'):
    n,ok=TextDialog.getText(dlg,'收藏分享','收藏名称',text=n)
    if not ok or not n.strip():return
   elif not message(dlg,'移除收藏','从桌面及开启同步的手机收藏中移除？',True):return
   name=(g.strip()+' › ' if g.strip() and g.strip()!='未分组' else '')+n.strip()
   try:items=self.favs.edit('delete' if op=='delete' else 'save',url,name);refresh()
   except Problem as e:message(dlg,'收藏',str(e))
  refresh();lst.itemDoubleClicked.connect(lambda _:edit('open'))
  row=box();layout.addLayout(row)
  for title,key in [('收藏链接','save'),('重命名','rename'),('分组','group'),('移除','delete'),('打开','open')]:
   row.addWidget(button(title,lambda k=key:edit(k)))
  dlg.exec();dlg.deleteLater()
 def check_update(self,manual=False):
  if not manual and not self.pref('updates',True):return
  if self.new_version:
   if manual:self.upgrade(True)
   return
  if self.checking:return
  self.checking=True;self.versionBtn.setText('  检查中…')
  def finish(v):
   self.checking=False;self.new_version=v or ''
   self.update_status='有新版 v'+v if v else ('检查失败，稍后重试' if v is None else '已是最新正式版')
   self.versionBtn.setText('  立即更新' if v else '  检查更新')
   self.versionBtn.setToolTip('当前 v'+VERSION+' · '+self.update_status)
   if manual and v:self.upgrade()
   elif manual:message(self,'检查更新','基于 v'+VERSION+' · '+self.update_status)
  def worker():
   try:v=latest()
   except Exception:v=None
   try:self.invoke.emit(lambda:finish(v))
   except RuntimeError:pass
  threading.Thread(target=worker,daemon=True).start()
 def account_refresh(self):
  if self.busy:return
  if not (installed()):
   self.account.setText('迅雷 · 未配置');return
  self.account.setText('迅雷 · 连接中')
  def read():
   c=Cloud()
   sid=c.thunder()
   if not sid:return '迅雷 · 未挂载'
   record=c.api('admin/storage/get?id='+str(int(sid)))
   user=str(json.loads(record['addition']).get('username') or '').strip()
   phone=re.fullmatch(r'(?:\+?86)?(1\d{10})',user)
   if phone:
    n=phone[1];masked=n[:3]+'****'+n[-4:]
   else:
    x=user.split('@')[0]
    masked=(x[:2]+'***'+x[-1:] if len(x)>4 else '***')+('@…' if '@' in user else '')
   try:c.ls('/迅雷')
   except Exception:return '迅雷  '+masked+'  ·  待验证'
   return '迅雷  '+masked+'  ·  已连接'
  self.run(read,self.account.setText,lambda:self.account.setText('迅雷 · 未连接'))
 def clear_results(self):
  if self.busy or not self.rows:return
  # Clearing the visible log must never remove a saved job.
  self.work=None;self.batch=uuid.uuid4().hex;self.rows.clear();self.metrics=dict.fromkeys(self.metrics,0);self.update_stats();self.log.clear();self.progress.reset()
  self.count();self.tab(1);self.status('已清空本次转存记录，云盘文件和已导出的清单不受影响')
 def result_actions(self):
  self.again.setEnabled(bool(not self.busy and self.work and self.work.pending()))
  self.again.setText('改名并重试' if not self.busy and self.work and self.work.rename else '重试失败及未处理')
  for b in [self.erase,self.export]:b.setEnabled(bool(self.rows) and not self.busy)
 def toggle_max(self):
  if self.isMaximized():self.showNormal()
  else:self.showMaximized()
 def edges(self,pos):
  E=Qt.Edge
  if self.isMaximized():return E(0)
  x,y=pos.x(),pos.y()
  return (E.LeftEdge if x<7 else E.RightEdge if x>=self.width()-7 else E(0)) | (E.TopEdge if y<7 else E.BottomEdge if y>=self.height()-7 else E(0))
 def mouseMoveEvent(self,e):
  E=Qt.Edge;Curs=Qt.CursorShape
  edges=self.edges(e.position())
  if edges in (E.LeftEdge|E.TopEdge,E.RightEdge|E.BottomEdge):shape=Curs.SizeFDiagCursor
  elif edges in (E.LeftEdge|E.BottomEdge,E.RightEdge|E.TopEdge):shape=Curs.SizeBDiagCursor
  elif edges & (E.LeftEdge|E.RightEdge):shape=Curs.SizeHorCursor
  elif edges:shape=Curs.SizeVerCursor
  else:shape=Curs.ArrowCursor
  self.setCursor(shape)
 def mousePressEvent(self,e):
  if e.button()==Qt.MouseButton.LeftButton:
   edges=self.edges(e.position())
   if edges:self.windowHandle().startSystemResize(edges)
   elif e.position().y()<68:self.windowHandle().startSystemMove()
 def mouseDoubleClickEvent(self,e):
  if e.button()==Qt.MouseButton.LeftButton and e.position().y()<68:self.toggle_max()
 def changeEvent(self,e):
  super().changeEvent(e)
  if e.type()==QEvent.Type.WindowStateChange and hasattr(self,'maxbtn'):
   self.maxbtn.setIcon(icon('restore' if self.isMaximized() else 'max'))
   self.maxbtn.setToolTip('还原' if self.isMaximized() else '最大化')
 def paintEvent(self,e):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  bounds=QRectF(self.rect()).adjusted(.5,.5,-.5,-.5)
  shape=QPainterPath();r=0 if self.isMaximized() else 17;shape.addRoundedRect(bounds,r,r)
  p.setClipPath(shape)
  if skins.current():skins.background(p,shape,self.width(),self.height());p.end();return
  if light():
   g=QLinearGradient(0,0,self.width()*.65,self.height())
   for t,c in [(0,'#fff5ed'),(.55,'#fae9de'),(1,'#f2dfd2')]:g.setColorAt(t,QColor(c))
   p.fillPath(shape,g);p.end();return
  p.fillPath(shape,QColor('#171a23'))
  for x,y,radius,rgb in [(.17,.04,.55,(118,94,243)),(.93,.88,.49,(21,187,145)),(.53,.48,.37,(54,80,133))]:
   g=QRadialGradient(QPointF(self.width()*x,self.height()*y),self.width()*radius)
   intensity=100 if x!=.53 else 22
   for k,v in [(0,1),(.32,.71),(.65,.21),(1,0)]:g.setColorAt(k,QColor(*rgb,round(v*intensity)))
   p.fillPath(shape,g)
  p.setClipping(False);p.setPen(QPen(QColor(255,255,255,43),1));p.drawPath(shape);p.end()
 def position_pill(self,animate):
  rect=self.tabs[int(self.tabs[1].isChecked())].geometry()
  self.slide.stop()
  if animate and self.isVisible() and motion():
   self.slide.setStartValue(self.pill.geometry());self.slide.setEndValue(rect);self.slide.start()
  else:self.pill.setGeometry(rect)
 def tab(self,j):
  changing=getattr(self,"active_page",-1)!=j;self.active_page=j
  self.form.setVisible(not j);self.heading.setText('转存结果' if j else '分享目录')
  self.subhead.setText('本次任务' if j else '搜索结果' if self.query else '浏览')
  if changing and self.isVisible() and motion():
   self.fade.stop();self.stack.setGraphicsEffect(QGraphicsOpacityEffect(self.stack));self.fade.start()
  for i,b in enumerate(self.tabs):b.setChecked(i==j)
  if changing and self.isVisible():self.position_pill(True)
  self.statsBox.setVisible(j==1);self.outcome.setVisible(j==1);self.addBtn.setVisible(j==0)
  for b in [self.sorter,self.types,self.modeBox,self.sizeBtn,self.searchBar,self.all,self.none]:b.setVisible(j==0)
  self.again.setVisible(j==1);self.erase.setVisible(j==1);self.export.setVisible(j==1);self.result_actions()
  empty=not (self.src if not j else self.log).topLevelItemCount()
  self.stack.setCurrentIndex(3 if j==0 and self.query else (2 if empty else j))
  self.all.setText(('全选当前' if self.scanning or self.preloading else '全选结果') if self.query else '全选')
  self.title.setText('打开一个分享' if not j else '暂无转存结果')
  self.hint.setText('粘贴链接，或从左侧「我的收藏」打开' if not j else '每个文件的校验结果会显示在这里')
  self.cta.setVisible(j==0)
 def status(self,s):
  self.msg.setText(s);self.msg.setToolTip(s)
 def cancel(self):
  self.draining=False;self.after_scan=False;self.stop.set();self.status('正在停止目录扫描…' if self.scanning else '正在停止，等待当前批次核对完成…')
 def close_window(self):
  if self.pref('trayOnClose') and QSystemTrayIcon.isSystemTrayAvailable():
   self.hide()
  else:self.close()
 def closeEvent(self,e):
  self.bg.set()
  if self.busy:self.waitclose=True;self.cancel();e.ignore()
 def lock(self,b):
  if not b and self.transferring:
   self.transferring=False
   if self.mobile:self.mobile.sending=False
  self.addBtn.setEnabled(not b);self.sorter.setEnabled(not b)
  self.types.setEnabled(not b and bool(self.share));self.preloadBtn.setEnabled(not b)
  self.busy=b
  for tool in (self.modeBox,self.sizeBtn,self.wordsBtn):tool.setEnabled(not b or self.scanning)
  for w in (self.movebtn,self.managebtn,self.link,self.dst,self.custom,self.parse,self.browse,self.all,self.none,self.export,self.cta,self.src,self.find,self.exclude):w.setEnabled(not b)
  self.retry.setEnabled(not b);self.view.setEnabled(not b);self.find.setEnabled(not b and bool(self.share));self.exclude.setEnabled(self.find.isEnabled());self.all.setEnabled(not b);self.halt.setVisible(b);self.start.setEnabled(not b and bool(self.choices()))
  self.account.setEnabled(not b);self.result_actions()
  if not b and self.waitclose:QTimer.singleShot(0,self.close)
 def run(self,fn,done,fail=None):
  if self.busy:return
  self.lock(True);self.stop.clear();self.progress.setRange(0,0);self.progress.show()
  def finish(result,error):
   self.progress.hide();self.lock(False)
   if error:
    if fail:fail()
    self.status(error)
   else:done(result)
  def worker():
   try:data=fn()
   except Exception as e:
    err=str(e) if isinstance(e,Problem) else '操作未完成，请检查代理和本机挂载后重试 · '+type(e).__name__
    self.invoke.emit(lambda:finish(None,err))
   else:self.invoke.emit(lambda:finish(data,None))
  threading.Thread(target=worker,daemon=True).start()
 def paste(self):
  self.link.setText(QApplication.clipboard().text().strip());self.load()
 def load(self):
  if self.busy:return
  self.debounce.stop()
  url=self.link.text().strip()
  if not url:self.link.setFocus();self.status('请先输入分享链接');return
  self.bg.set();self.bg=threading.Event();self.preloading=False;self.preloadBtn.hide()
  self.files=self.folders=0;self.stats=(0,0,0)
  self.types.blockSignals(True);self.types.setCurrentIndex(0);self.types.blockSignals(False);self.kind=KINDS[0];self.query=''
  self.indexed=False;self.share=None;self.roots=[];self.indexrows=[];self.hits.reset_items([])
  for field in (self.find,self.exclude):
   field.blockSignals(True);field.clear();field.resetButton.hide();field.blockSignals(False)
  self.excluded=();self.bounds=None;self.last_bounds=None;self.range_input=('','',0);self.sizeBtn.setText('文件大小');self.sizeBtn.setToolTip('')
  self.src.clear();self.loaded.clear();self.count();self.tab(0);self.status('正在解析分享链接…')
  persist=self.pref('persistentSearch');rebuild=getattr(self,'rebuild_url',None)==url;self.rebuild_url=None
  def get():
   s=Share(url,self.stop.is_set);si.configure(s,'desktop',persist);s.rebuild=rebuild;return s,s.root()
  def done(pair):
   self.share,a=pair;self.roots=a;self.types.setEnabled(True);self.find.setEnabled(True);self.exclude.setEnabled(True);self.net.setText("    "+self.share.mode);self.insert(None,a);self.tab(0)
   if self.pref("preload",True) or si.pinned(self.share):self.start_bg()
   else:self.preloadBtn.show();self.preloadBtn.setText("开始预加载")
   library=self.saved_words()
   if library['auto']:self.exclude.setText(library['text'])
  self.run(get,done)
 def toggle_bg(self):
  if self.preloading:self.bg.set();self.preloadBtn.setText('暂停中')
  elif self.share and not self.busy:self.start_bg()
 def start_bg(self):
  self.bg.set();self.bg=event=threading.Event()
  self.preloading=True;self.indexrows=[];self.files=0;self.folders=0;self.stats=(0,0,0);self.seen_hash=set()
  if self.query:self.hits.reset_items([]);self.count();self.show_progress()
  self.preloadBtn.show();self.preloadBtn.setText('暂停预加载')
  share,roots=self.share,self.roots
  def update(rows,d,left,err):
   if self.bg is not event:return
   self.add_index(rows,d,left,err)
   if not self.busy and not self.query and self.tabs[0].isChecked():self.status(f'预加载 · {self.files} 文件 · {self.folders} 目录 · 待查 {left} 目录')
   self.preloadBtn.setToolTip(f'已读取 {len(self.indexrows)} 项，剩余 {left} 个目录')
  def finish(pair):
   if self.bg is not event:return
   stopped,errors=pair;self.preloading=False;self.indexed=not stopped and not errors
   self.preloadBtn.setVisible(not self.indexed);self.preloadBtn.setText('继续预加载')
   if self.query:self.show_progress();self.all.setText('全选结果')
   if not self.busy and self.tabs[0].isChecked():
    self.status(f'预加载完成 · {self.files} 文件 · {self.folders} 目录'+getattr(share,'index_note','') if self.indexed else '预加载未完成，请稍后继续')
  def worker():
   try:
    pair=scan(share,roots,event.is_set,lambda *args:self.invoke.emit(lambda:update(*args)))
    self.invoke.emit(lambda:finish(pair))
   except RuntimeError:pass
  threading.Thread(target=worker,daemon=True).start()
 def add_index(self,rows,d,left,err):
  for f,_,_ in rows:mark(f,self.seen_hash)
  count=sum(bool(f["folder"]) for f,_,_ in rows);self.folders+=count;self.files+=len(rows)-count
  self.indexrows.extend(rows);self.stats=(d,left,err)
  if self.preloading and self.roots and len(self.roots)==1 and self.roots[0]['folder'] and not self.busy and not self.query:
   key=self.roots[0]['id']
   if key not in self.loaded and key in getattr(self.share,'cache',{}) and self.src.topLevelItemCount()==1:
    top=self.src.topLevelItem(0);self.insert(top,self.share.cache[key]);top.setExpanded(True)
  if self.query:self.hits.append(self.matches(rows));self.show_progress()
  if self.query and self.sorter.currentIndex() and not self.sortTimer.isActive():self.sortTimer.start(400)
 def insert(self,parent,items):
  root=parent or self.src.invisibleRootItem()
  tick=parent and parent.checkState(0)==C.Checked
  self.src.blockSignals(True)
  for f in sorted(items,key=lambda i:(not i['folder'],i['name'].casefold())):
   d=f['folder'];item=FileItem(root,[f['name'],'文件夹' if d else '文件','—' if d else size(f['size'])])
   item.setData(0,R,f);item.setToolTip(0,f['name'])
   item.setIcon(0,icon('folder' if d else 'file','#c1b8ff' if d else '#a5dbf4'))
   item.setCheckState(0,C.Checked if tick else C.Unchecked)
   if d:item.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator)
  if parent:
   self.loaded.add(parent.data(0,R)['id'])
   if not items:parent.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.DontShowIndicatorWhenChildless)
  if self.sorter.currentIndex():self.sort_files()
  self.src.blockSignals(False);self.filter();self.count()
  self.status(f'本层 {len(items)} 项，整夹转存会保留目录结构')
 def expand(self,i):
  f=i.data(0,R)
  if not f or not f['folder'] or f['id'] in self.loaded:return
  if self.busy:i.setExpanded(False);return
  self.status('正在读取 '+f['name'])
  self.run(lambda:self.share.ls(f['id']),lambda a:self.insert(i,a),lambda:i.setExpanded(False))
 def choices(self):
  if self.query:return self.hits.choices()
  out=[]
  def visit(i):
   for j in range(i.childCount()):
    c=i.child(j);s=c.checkState(0)
    if s==C.Checked:out.append(c.data(0,R))
    elif s==C.PartiallyChecked:visit(c)
  visit(self.src.invisibleRootItem());return out
 def down(self,item,state):
  item.setCheckState(0,state)
  for j in range(item.childCount()):self.down(item.child(j),state)
 def changed(self,item,col):
  with QSignalBlocker(self.src):
   self.down(item,item.checkState(0))
   node=item.parent()
   while node:
    any_selected=any(node.child(j).checkState(0)!=C.Unchecked for j in range(node.childCount()))
    node.setCheckState(0,C.PartiallyChecked if any_selected else C.Unchecked)
    node=node.parent()
  self.count()
 def count(self,*a):
  n=len(self.choices());self.summary.setText(f'已选 {n} 项');self.start.setEnabled(n>0 and (not self.busy or (self.scanning and bool(self.query) and not self.after_scan)))
 def setup_search(self):
  self.scanning=False;self.after_scan=False;self.indexed=False;self.indexrows=[];self.roots=[];self.query=''
  self.debounce=QTimer(self);self.debounce.setSingleShot(True);self.debounce.setInterval(160);self.debounce.timeout.connect(self.search)
  self.find.returnPressed.connect(self.search);self.exclude.returnPressed.connect(self.search)
  self.hits=Hits(self);self.view=QTableView();self.view.setFont(QApplication.font());self.view.setIconSize(QSize(20,20));self.view.setModel(self.hits)
  self.view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
  self.view.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
  self.view.setShowGrid(False);self.view.setFrameShape(QFrame.Shape.NoFrame)
  self.view.verticalHeader().hide();self.view.verticalHeader().setDefaultSectionSize(40)
  self.view.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)
  self.view.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch)
  self.view.setColumnWidth(1,265);self.view.setColumnWidth(2,74);self.view.setColumnWidth(3,128)
  self.view.setStyleSheet('QTableView::item{padding:4px;border-bottom:1px solid rgba(255,255,255,23)}')
  self.view.setTextElideMode(Qt.TextElideMode.ElideMiddle)
  self.view.doubleClicked.connect(self.hit_toggle)
  panel=QWidget();layout=box(panel,True,4);line=box();layout.addLayout(line)
  self.scanlabel=label('','color:#d8dded;font-size:14px');line.addWidget(self.scanlabel,1)
  self.scanbar=QProgressBar();self.scanbar.setTextVisible(False);self.scanbar.setFixedWidth(94);line.addWidget(self.scanbar)
  self.retry=button('继续扫描',self.search,None,'flat');line.addWidget(self.retry)
  layout.addWidget(self.view);self.stack.addWidget(panel)
  self.find.setToolTip('搜索整个分享的文件名及文件夹名，空格分隔多个关键词。清空搜索返回目录。')
 def hit_toggle(self,index):
  if index.column()!=0:return
  self.hits.setData(index,C.Unchecked if self.hits.items[index.row()][0]['id'] in self.hits.checked else C.Checked,Qt.ItemDataRole.CheckStateRole)
 def matches(self,rows):
  terms=si.terms(self.query)
  hits=[]
  for r in rows:
   f=r[0]
   if not accepts(f,self.kind) or not si.in_range(f,self.bounds):continue
   if '_search' not in f:f['_search']=norm(f['name'])
   name=f['_search']
   if si.matches(name,terms,r[1],self.excluded,self.any_word):hits.append(r)
  return hits
 def filter(self,*_):
  self.debounce.stop()
  q=norm(self.find.text())
  kind=self.types.currentText()
  excluded=si.terms(self.exclude.text())
  any_word=bool(self.modeBox.currentIndex())
  self.find.setPlaceholderText('名称包含任意关键词' if any_word else '名称需包含全部关键词')
  if (kind!=KINDS[0] or excluded or self.bounds) and not q:q=' '
  changed=self.last_bounds!=self.bounds or any_word!=self.any_word
  self.last_bounds=self.bounds;self.any_word=any_word
  if not changed and q==self.query and self.kind==kind and excluded==self.excluded:return
  candidates=self.hits.items if not changed and not self.any_word and self.kind==kind and self.query and self.excluded==excluded and q.startswith(self.query) else self.indexrows
  self.kind=kind
  self.query=q;self.excluded=excluded
  self.hits.reset_items(self.matches(candidates) if q else [])
  if q and self.sorter.currentIndex():self.sort_hits()
  self.tab(0);self.count()
  if not q:
   if self.scanning:self.cancel();self.all.setEnabled(False);self.none.setEnabled(False)
   else:self.status('已返回分享目录，原目录勾选已保留')
   return
  self.retry.hide()
  self.scanlabel.setText('正在查找…')
  self.status('修改关键词会清空搜索勾选。整夹转存也会跳过排除项。')
  if self.indexed or self.scanning or self.preloading:self.show_progress()
  else:self.debounce.start()
 def show_progress(self):
  d,left,err=self.stats
  self.scanbar.setRange(0,max(1,d+left+err));self.scanbar.setValue(d+err if d+left+err else int(self.indexed));self.scanbar.setVisible(self.preloading or self.scanning)
  label='预加载中' if self.preloading else '扫描中' if self.scanning else ('扫描完成'+getattr(self.share,'index_note','') if self.indexed else '部分结果')
  self.scanlabel.setText(f'{label}   ·   匹配 {len(self.hits.items)} 项   ·   {self.files} 文件 · {self.folders} 目录 · 待查 {left}'+(f'   ·   失败 {err}' if err else ''))
  self.retry.setVisible(not self.scanning and not self.indexed and not self.preloading)
 def search(self):
  self.debounce.stop()
  if not self.query or self.busy or self.indexed or self.preloading:return
  if not self.share:
   self.scanlabel.setText('请先解析分享链接');return
  self.seen_hash=set();self.scanning=True;self.files=0;self.folders=0;self.stats=(0,0,0);self.after_scan=False
  self.indexrows=[];self.hits.reset_items([]);self.count();self.show_progress();self.tab(0)
  def update(rows,d,left,err):
   self.add_index(rows,d,left,err)
  def job():
   return scan(self.share,self.roots,self.stop.is_set,lambda *args:self.invoke.emit(lambda:update(*args)))
  def done(pair):
   stopped,errors=pair;self.scanning=False;self.indexed=not stopped and not errors
   self.scanlabel.setToolTip('未读取目录：\n'+'\n'.join(errors[:50]) if errors else '')
   self.show_progress();self.count();self.tab(0)
   self.find.setEnabled(True);self.exclude.setEnabled(True);self.view.setEnabled(True)
   self.status(('直接勾选搜索结果即可转存，整夹会跳过排除项' if self.indexed else '仅显示已扫描部分，可继续扫描') if self.query else '已返回分享目录')
   if errors and errors[0].startswith('请求过于频繁'):self.status(errors[0])
   if self.after_scan and not self.waitclose:
    self.after_scan=False;self.begin()
  self.preloadBtn.hide()
  self.run(job,done,lambda:done((True,[])))
  self.all.setText('全选当前');self.find.setEnabled(True);self.exclude.setEnabled(True);self.view.setEnabled(True)
  self.all.setEnabled(True);self.none.setEnabled(True)
 def setall(self,on):
  if self.query:return self.hits.select(on)
  if self.busy:return
  self.src.blockSignals(True)
  for i in range(self.src.topLevelItemCount()):self.down(self.src.topLevelItem(i),C.Checked if on else C.Unchecked)
  self.src.blockSignals(False);self.count()
 def manage(self):
  if not installed():return self.migrate()
  self.status('正在连接 OpenList…')
  self.run(lambda:Cloud(),lambda c:(self.status('已打开本机 OpenList 管理页'),QDesktopServices.openUrl(QUrl(admin_url()))))
 def migrate(self):
  if self.busy:return
  d=Panel(self);d.setWindowTitle('迅雷授权迁移');d.setMinimumWidth(510)
  l=box(d,True,12,22)
  text='独立 OpenList · 本机 5244' if external_home() else ('便携版 OpenList · 本机 15244' if installed() else '首次使用 · 可直接导入加密备份')
  l.addWidget(label(text,'font-weight:bold;font-size:17px'))
  l.addWidget(label('备份包含迅雷账号、密码、设备信息和挂载参数。\n请将口令和备份分开保管，不要在聊天中发送。\n新设备可能仍需短信验证。','color:#80516d' if light() else 'color:#dadee8'))
  def choose(which):
   d.accept()
   if which=='test':
    self.status('正在检查 /迅雷 …')
    self.account_refresh()
   else:self.credentials(which)
  for key,name in [('export','加密导出当前迅雷配置'),('import','导入 .p2tx 备份'),('init','首次配置，不导入备份'),('test','检查迅雷连接')]:
   if key=='init' and (installed()):continue
   if key in ('export','test') and not (installed()):continue
   l.addWidget(button(name,lambda k=key:choose(k),None,'blue' if key==('export' if installed() else 'import') else ''))
  d.exec()
 def credentials(self,mode):
  from vault import read_backup,BackupError
  fresh=not installed()
  export=mode=='export';path=''
  if export:
   path=Files.getSaveFileName(self,'备份请保存在便携包外','迅雷配置-'+time.strftime('%Y%m%d-%H%M')+'.p2tx','加密配置 (*.p2tx)')[0]
  elif mode=='import':
   path=Files.getOpenFileName(self,'选择加密备份','','加密配置 (*.p2tx)')[0]
  if not path and mode!='init':return
  d=Panel(self);d.setWindowTitle('配置迁移');d.setMinimumWidth(480);l=box(d,True,10,20)
  if path:l.addWidget(label(Path(path).name,'font-weight:bold'))
  def field(title):
   e=Field();e.setEchoMode(QLineEdit.EchoMode.Password);e.setPlaceholderText(title);l.addWidget(e);return e
  if mode!='init':
   pw=field('设置独立备份口令，至少 12 位' if export else '输入导出时设置的口令')
   if export:pw2=field('再次输入备份口令')
  if fresh:
   l.addWidget(label('为此电脑的 OpenList 设置管理密码，用户名 admin。\n仅在本机管理挂载时使用，请妥善保存。'))
   adm=field('新的 OpenList 管理密码，至少 12 位');adm2=field('再次输入管理密码')
  if mode=='import':
   l.addWidget(label('仅导入你自己的备份。导入会在本机保存迅雷配置，\n并连接迅雷尝试登录。已有挂载不会被覆盖。'))
  err=label('','color:#b33f64' if light() else 'color:#ffc8bb');l.addWidget(err)
  def accept():
   if export and (pw.text()!=pw2.text() or len(pw.text().strip())<12):return err.setText('两次口令须相同且至少 12 位')
   if fresh and (adm.text()!=adm2.text() or len(adm.text().strip())<12):return err.setText('两次管理密码须相同且至少 12 位')
   if fresh and mode=='import' and adm.text()==pw.text():return err.setText('管理密码请勿与备份口令相同')
   d.accept()
  l.addWidget(button({'export':'加密并保存','import':'导入并验证','init':'初始化'}[mode],accept,None,'blue'))
  if not d.exec():d.deleteLater();return
  secret=pw.text() if mode!='init' else ''
  admin=adm.text() if fresh else None
  for edit in d.findChildren(QLineEdit):edit.clear()
  d.deleteLater()
  def job():
   try:
    if export:return Cloud().backup(path,secret)
    fields=read_backup(path,secret) if mode=='import' else None
    c=Cloud(admin)
    return c.restore(fields) if fields else '初始化完成，请点击 OpenList，使用 admin 添加 /迅雷 挂载'
   except BackupError as ex:raise Problem(str(ex)) from None
  self.status('正在处理本机授权配置…')
  self.run(job,lambda msg:(self.status(msg),message(self,'配置迁移',msg),self.account_refresh()))
 def pick(self):
  dlg=Panel(self);dlg.setWindowTitle('选择迅雷目录');dlg.resize(540,450)
  l=box(dlg,True,10,18);row=box();l.addLayout(row)
  path=label('/稍后看');lst=QListWidget();error=label('');l.addWidget(lst);l.addWidget(error)
  def visit(s):
   if self.busy:return
   error.setText('读取中…');ok.setEnabled(False);lst.clear()
   def display(data):
    path.setText(s);ok.setEnabled(True);error.setText('双击进入文件夹，或选中后确定')
    for n in sorted(i['name'] for i in data.values() if i['is_dir']):lst.addItem(QListWidgetItem(icon('folder','#c1b8ff'),n))
   self.run(lambda:Cloud().ls(target(s)),display,lambda:error.setText('读取失败，请检查 OpenList 中的迅雷挂载'))
  def chosen():
   return path.text().rstrip('/')+'/'+lst.currentItem().text() if lst.currentItem() else path.text()
  row.addWidget(button('上一级',lambda:visit(path.text().rsplit('/',1)[0] if path.text()!='/稍后看' else '/稍后看'),'up'));row.addWidget(path,1)
  ok=button('确定',dlg.accept,'folder','blue');l.addWidget(ok)
  lst.itemDoubleClicked.connect(lambda _:visit(chosen()));visit('/稍后看')
  if dlg.exec():self.dst.setText(chosen());self.custom.clear()
 def plan_names(self,choices):
  if not self.askNames.isChecked():return choices
  from batch import name_options,apply_names
  names={}
  for key,original,suggested in name_options(choices):
   value,ok=TextDialog.getText(self,'转存前改名','原名：'+original+'\n确认建议名或自行输入。只改迅雷中的名称。',text=suggested)
   if not ok:return None
   names[key]=value
  return apply_names(choices,names)
 def begin(self,remote=None,cross=None,excluded=()):
  remote=isinstance(remote,tuple) and remote
  if not remote and self.scanning and self.query and self.choices():
   self.after_scan=True;self.stop.set()
   for w in [self.modeBox,self.wordsBtn,self.sizeBtn,self.find,self.exclude,self.view,self.start,self.all,self.none]:w.setEnabled(False)
   self.status('正在结束搜索，将转存已选项目…');return
  choices,share,destination,custom=remote or (self.choices(),self.share,self.dst.text(),self.custom.text())
  if not choices or self.busy:return
  try:
   if not remote:
    choices=self.plan_names(choices)
    if not choices:return
   work=Batch(share,choices,destination,custom,excluded if remote else self.excluded);work.cross=self.pref('cross') if cross is None else cross
   self.remember(work,choices,'执行中');self.work=work
  except Problem as e:
   if remote:raise
   self.status(str(e));return
  self.execute_batch()
 def retry_batch(self):
  if self.busy or not self.work or not self.work.pending():return
  batch=self.batch;changes={}
  for p,suggested in self.work.suggestions().items():
   name,ok=TextDialog.getText(self,'改名并重试','迅雷未接受该名称：'+p[3:]+'\n确认建议名或输入新名称，仅修改本次目标。',text=suggested)
   if not ok or batch!=self.batch or self.busy:return
   changes[p]=name
  try:self.work.remap(changes)
  except Problem as e:self.status(str(e));return
  self.execute_batch()
 def execute_batch(self):
  self.bg.set()
  work=self.work
  try:self.save_job(work,'执行中')
  except Exception:self.draining=False;self.status('无法保存断点，已暂停');return
  self.outcome.setCurrentIndex(0)
  self.batch=uuid.uuid4().hex;self.transferring=True
  self.metrics=dict.fromkeys(self.metrics,0);self.update_stats();self.debounce.stop();self.rows=[];self.log.clear();self.tab(1);self.status('正在读取所选项目…')
  offset=0
  def progress(n):
   self.progress.setRange(0,max(1,n));self.progress.setValue(0);self.summary.setText(f'已处理 0 / {n}')
  def record(path,f,s,replay=False):
   self.measure(s,f["size"],replay)
   name=f['name'];self.rows.append((s,name,path[3:] or '/',f['size'],f['hash']))
   item=QTreeWidgetItem(self.log,[name,size(f['size']),s]);item.setToolTip(0,path+'/'+name);item.setToolTip(2,s)
   if f.get('original_name'):item.setToolTip(0,'原名：'+f['original_name']+'\n目标：'+path+'/'+name)
   if not replay and getattr(work,'recovered',False):work.changes.append((path,f,s))
   self.tint(item);item.setHidden(not status_visible(s,self.outcome.currentText()))
   if f.get('_duplicate'):item.setToolTip(2,'已存在于 '+f['_duplicate'])
   self.stack.setCurrentIndex(1) if self.tabs[1].isChecked() else None;self.log.scrollToItem(item);self.progress.setValue(len(self.rows)-offset)
   self.summary.setText(f'已处理 {len(self.rows)-offset} / {self.progress.maximum()}')
  if getattr(work,'recovered',False):work.changes=[]
  for previous in work.finished:record(*previous,replay=True)
  offset=len(self.rows)
  def job():
   last=time.monotonic()
   def checkpoint(force=False,folders=None):
    nonlocal last
    if force or time.monotonic()-last>12:
     self.jobs.store(work,'执行中',folders);last=time.monotonic()
   if hasattr(work,'jid'):work.checkpoint=checkpoint
   return work.run(self.stop.is_set,lambda n:self.invoke.emit(lambda:progress(n)),lambda *args:self.invoke.emit(lambda:record(*args)),Cloud)
  def done(n):
   if getattr(work,'recovered',False):
    import recovered
    try:recovered.save(work)
    except Exception:self.status('无法更新加密记录，已保留原记录')
   self.save_totals();self.update_stats()
   pending=work.pending()
   if hasattr(work,'jid'):
    try:
     if pending:self.save_job(work,'已暂停' if self.stop.is_set() else '待重试')
     else:self.jobs.sql('DELETE FROM jobs WHERE id=?',work.jid);self.refresh_jobs()
    except Exception:self.draining=False;self.status('断点更新失败，请检查磁盘');return
   self.summary.setText(('已停止' if self.stop.is_set() else '有待重试项目' if pending else '处理完成')+f'   本次 {n} 项')
   counts=Counter(r[0] if r[0] in ('已校验','已存在','重复已跳过','目录已就绪','未处理') else '失败' for r in self.rows)
   self.status((f'自动改名 {work.auto_count} 个目录  ·  ' if work.auto_count else '')+('迅雷未接受部分名称，请点击「改名并重试」  ·  ' if work.rename else '')+'    '.join(f'{k} {v}' for k,v in counts.items()))
   self.result_actions()
  def failed():
   if getattr(work,'recovered',False):
    import recovered
    try:recovered.save(work)
    except Exception:self.status('无法更新加密记录，已保留原记录')
   self.save_totals();self.update_stats()
   self.draining=False
   if hasattr(work,'jid'):self.jobs.sql("UPDATE jobs SET status='已中断' WHERE id=?",work.jid)
  self.run(job,done,failed)
 def save(self):
  if not self.rows:self.status('暂无结果');return
  path,_=Files.getSaveFileName(self,'加密导出 · 绑定当前 Windows 用户','转存结果.p2tr','加密转存记录 (*.p2tr)')
  if not path:return
  if not path.lower().endswith('.p2tr'):return self.status('请使用 .p2tr 扩展名')
  try:
   from jobs import seal,unseal
   blob=seal(dict(format='p2tr-v1',rows=self.rows))
   if len(unseal(blob)['rows'])!=len(self.rows):raise ValueError()
   f=QSaveFile(path)
   if not f.open(QIODevice.OpenModeFlag.WriteOnly) or f.write(blob)!=len(blob) or not f.commit():raise OSError()
   self.status('已加密导出，仅限当前 Windows 用户解密')
  except Exception:self.status('加密导出失败，请检查保存位置和权限')
class GlassStyle(QProxyStyle):
 def pixelMetric(self,metric,option=None,widget=None):
  if isinstance(widget,(QTreeWidget,QTableView,QListWidget)):
   if metric==QStyle.PixelMetric.PM_IndicatorWidth:return 21
   if metric==QStyle.PixelMetric.PM_FocusFrameHMargin:return 4
  return super().pixelMetric(metric,option,widget)
 def drawPrimitive(self,element,option,painter,widget=None):
  if element==QStyle.PrimitiveElement.PE_FrameFocusRect and isinstance(widget,PressButton):return
  if element not in (QStyle.PrimitiveElement.PE_IndicatorItemViewItemCheck,QStyle.PrimitiveElement.PE_IndicatorCheckBox):
   return super().drawPrimitive(element,option,painter,widget)
  painter.save();painter.setRenderHint(QPainter.RenderHint.Antialiasing)
  painter.translate(QRectF(option.rect).center())
  mixed=option.state & QStyle.StateFlag.State_NoChange
  checked=option.state & QStyle.StateFlag.State_On
  color=QColor('#8675ff') if mixed or checked else QColor('#aeb3c7')
  if skins.current():color=QColor(skins.current().focus if mixed or checked else skins.current().sub)
  elif light():color=QColor('#eb6495' if mixed or checked else '#dfa1ba')
  painter.setBrush(color if mixed or checked else QColor(255,255,255,15))
  painter.setPen(QPen(color,1));painter.drawRoundedRect(QRectF(-7,-7,14,14),4,4)
  painter.setPen(QPen(QColor('#111925' if skins.key()=='finance' else 'white'),1.8,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
  if mixed:painter.drawLine(-3,0,3,0)
  elif checked:painter.drawPolyline(QPolygonF([QPointF(-3.6,0),QPointF(-1,2.7),QPointF(3.8,-2.8)]))
  painter.restore()
def app():
 if sys.platform=="win32":os.environ.setdefault("QT_QPA_PLATFORM","windows:fontengine=freetype")
 QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
 a=QApplication(sys.argv)
 font=QFont('Microsoft YaHei UI');font.setPixelSize(16)
 font.setHintingPreference(QFont.HintingPreference.PreferVerticalHinting)
 font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias|QFont.StyleStrategy.NoSubpixelAntialias)
 a.setFont(font)
 for cls in ("QAbstractItemView","QTableView","QTreeView","QListView","QHeaderView","QMenu"):a.setFont(font,cls)
 a.setStyle(GlassStyle('Fusion'));pal=a.palette()
 for role,col in [('Highlight','#6359b5'),('HighlightedText','#ffffff'),('PlaceholderText','#bdc1d2'),('Link','#99d6ff'),('Accent','#8574ff')]:
  if hasattr(QPalette.ColorRole,role):pal.setColor(getattr(QPalette.ColorRole,role),QColor(col))
 for role,col in [('Window','#232636'),('WindowText','#f4f5ff'),('Base','#272a39'),('Button','#383c50'),('ButtonText','#f4f5ff'),('Text','#f4f5ff'),('AlternateBase','#303547')]:
  pal.setColor(getattr(QPalette.ColorRole,role),QColor(col))
 a.setPalette(pal);a.setStyleSheet(style);return a
if __name__=='__main__':
 a=app()
 import tempfile
 singleton=QLockFile(str(Path(tempfile.gettempdir())/'P2T-Portable.lock'))
 if not ('--self-test' in sys.argv) and not singleton.tryLock(20000 if '--after-update' in sys.argv else 100):
  message(None,'便携版','已有便携版窗口在运行。');sys.exit()
 a.aboutToQuit.connect(shutdown)
 w=Main()
 if '--self-test' in sys.argv:
  import core,vault,secrets
  try:
   with tempfile.TemporaryDirectory() as td:
    core.HOME=Path(td)/'test'
    w.grab()
    password=secrets.token_urlsafe(20)
    temp={k:'sample' for k in vault.FIELDS}
    assert vault.unseal(vault.seal(temp,password),password)==temp
    try:
     assert Cloud(password).thunder() is None
     assert Cloud().thunder() is None
    finally:shutdown()
  except Exception:sys.exit(3)
 else:
  from mobile import Mobile
  w.open_jobs()
  w.mobile=Mobile(w,scan)
  w.mobile.setup_isolation()
  try:w.mobile.persist()
  except Exception:
   message(w,'手机配对','无法读取原配对文件。已保留文件并暂停手机服务，请检查 Windows 用户和文件权限。')
   w.mobile.closed.set();w.mobile.info='原配对文件暂时无法读取，已保留。'
  a.aboutToQuit.connect(w.mobile.close)
  threading.Thread(target=w.mobile.start,daemon=True).start()
  w.show()
  QTimer.singleShot(1800,w.check_update);updater=QTimer(w);updater.timeout.connect(w.check_update);updater.start(86400000)
  if QSystemTrayIcon.isSystemTrayAvailable():
   tray=QSystemTrayIcon(w.windowIcon(),w);tray.setToolTip("PikPak2Thunder · 手机访问")
   from menus import tray_menu
   def restore_window():
    w.showNormal();w.raise_();w.activateWindow()
   menu=tray_menu(w,restore_window,icon)
   tray.setContextMenu(menu)
   tray.activated.connect(lambda reason:restore_window() if reason==QSystemTrayIcon.ActivationReason.Trigger else None)
   tray.show()
   QShortcut(QKeySequence("Ctrl+M"),w,activated=w.hide)
  if '--pair' in sys.argv:QTimer.singleShot(1300,w.mobile.dialog)
  if '--export' in sys.argv and (installed()):QTimer.singleShot(300,lambda:w.credentials('export'))
  elif not installed():QTimer.singleShot(300,w.migrate)
  else:QTimer.singleShot(0,w.account_refresh)
  sys.exit(a.exec())
