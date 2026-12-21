from core import *
from batch import Batch,ROOT,under
import csv, math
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
def svg(body,w=24,h=24,scale=3):
 px=QPixmap(w*scale,h*scale);px.fill(Qt.GlobalColor.transparent)
 p=QPainter(px);QSvgRenderer(QByteArray(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>'.encode())).render(p);p.end()
 px.setDevicePixelRatio(scale);return px
def icon(k,color='#515151'):
 return QIcon(svg(f'<path d="{paths[k]}" stroke="{color}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'))
grad="""<defs>
<linearGradient id="a" x1="0" y1="0" x2="0.85" y2="1"><stop stop-color="#eeeeee"/><stop offset=".48" stop-color="#858585"/><stop offset="1" stop-color="#252525"/></linearGradient>
<linearGradient id="b" x1="0" y1="0" x2=".8" y2="1"><stop stop-color="#ffffff" stop-opacity=".89"/><stop offset=".4" stop-color="#dddddd" stop-opacity=".72"/><stop offset="1" stop-color="#bbbbbb" stop-opacity=".95"/></linearGradient></defs>"""
def logo():
 return svg(grad+'''<rect x="1" y="1" width="46" height="46" rx="15" fill="url(#a)" stroke="white"/><path d="M2 32Q16 10 46 17V30Q27 21 4 39" fill="white" opacity=".18"/><path d="M11 20H34L26 12M37 28H14L22 36" fill="none" stroke="white" stroke-linejoin="round" stroke-linecap="round" stroke-width="4"/>''',48,48,5)
def artwork():
 return svg(grad+'''<ellipse cx="100" cy="106" rx="61" ry="6" fill="#797979" opacity=".12"/>
<g transform="rotate(-7 100 60)">
<rect x="50" y="29" width="100" height="70" fill="url(#a)" rx="12"/>
<path d="M50 58V29Q50 16 62 16H84Q90 16 100 29H135V58" fill="#949494"/>
<rect x="65" y="28" width="74" height="55" rx="7" fill="#f6f6f6" transform="rotate(15 102 54)"/>
<rect x="63" y="32" width="78" height="52" rx="7" fill="white" transform="rotate(4 102 54)"/>
<path d="M52 46H147Q161 46 157 60L150 92Q148 102 137 102H58Q46 102 45 91L41 58Q40 46 52 46Z" fill="url(#b)" stroke="#ffffff" stroke-width="2"/>
<path d="M44 70Q90 92 153 63L148 92Q146 100 137 100H58Q48 100 47 89Z" fill="#404040" opacity=".22"/>
<path d="M87 77H111M103 69L111 77L103 85" fill="none" stroke="white" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>
<circle cx="30" cy="75" r="6" fill="url(#b)" stroke="white"/><circle cx="156" cy="18" r="9" fill="url(#b)" stroke="white"/><path d="M174 57Q174 68 184 68Q174 68 174 80Q174 68 164 68Q174 68 174 57" fill="#909090"/>''',200,118)
def box(parent=None,vertical=False,gap=10,pad=0):
 l=(QVBoxLayout if vertical else QHBoxLayout)(parent);l.setContentsMargins(*([pad]*4));l.setSpacing(gap);return l
def label(text,style=''):
 w=QLabel(text);w.setTextFormat(Qt.TextFormat.PlainText);w.setStyleSheet(style);return w
def button(t,fn,k=None,mode=''):
 w=QPushButton(t);w.setObjectName(mode);w.clicked.connect(lambda:fn());w.setCursor(Qt.CursorShape.PointingHandCursor)
 if k:w.setIcon(icon(k,'white' if mode=='blue' else '#4e4e4e'));w.setIconSize(QSize(17,17))
 return w
class Glass(QWidget):
 def __init__(self):
  super().__init__();self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground);self.setAttribute(Qt.WidgetAttribute.WA_Hover)
 def paintEvent(self,event):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  r=QRectF(self.rect()).adjusted(2,1,-2,-5)
  p.setPen(Qt.PenStyle.NoPen)
  for i in range(1,5):
   p.setBrush(QColor(0,0,0,5));p.drawRoundedRect(r.translated(0,i),22,22)
  g=QLinearGradient(r.topLeft(),r.bottomRight())
  for loc,c in [(0,'#e9ffffff'),(.45,'#bdfafafa'),(1,'#aaffffff')]:g.setColorAt(loc,QColor(c))
  p.setBrush(g);p.setPen(QPen(QColor(255,255,255,240),1.5));p.drawRoundedRect(r,22,22)
  if getattr(self,'glow',None):
   p.setClipPath(self.clipshape(r))
   halo=QRadialGradient(QPointF(self.glow),175)
   halo.setColorAt(0,QColor(255,255,255,98));halo.setColorAt(1,QColor(255,255,255,0));p.fillRect(r,halo)
  p.end()
 def clipshape(self,r):
  path=QPainterPath();path.addRoundedRect(r,22,22);return path
 def event(self,e):
  if e.type() in (QEvent.Type.HoverMove,QEvent.Type.HoverLeave):
   self.glow=e.position().toPoint() if e.type()==QEvent.Type.HoverMove else None
   self.update()
  return super().event(e)
style="""
QWidget{color:#2e2e2e;font:14px "Microsoft YaHei UI";} QLabel{background:transparent;}
QDialog,QMessageBox{background:#f5f5f5}
QPushButton{background:rgba(255,255,255,155);border:1px solid rgba(255,255,255,235);border-radius:14px;padding:0 16px;min-height:36px;font-weight:500}
QPushButton:hover{background:#fff;border-color:#c1c1c1;color:#4c4c4c}
QPushButton:pressed{background:#e6e6e6}
QPushButton#blue{background:qlineargradient(x1:0,y1:0,x2:.3,y2:1,stop:0 #636363,stop:.3 #333333,stop:1 #191919);color:white;border:1px solid #494949;font-weight:bold;min-height:40px}
QPushButton#blue:hover{background:#151515}
QPushButton#blue:pressed{background:#4d4d4d}
QPushButton:disabled,QPushButton#blue:disabled{background:rgba(226,226,226,160);border-color:transparent;color:#939393}
QPushButton#flat{background:transparent;border:0;padding:0 8px;color:#505050}
QPushButton#flat:hover{background:rgba(255,255,255,190)}
QPushButton#flat:disabled{color:#9f9f9f}
QPushButton#tab{color:#6a6a6a;border-radius:13px;background:transparent;border-color:transparent;font-weight:bold;min-height:34px}
QPushButton#tab:checked{color:#191919;background:white;border-color:#dadada}
QLineEdit{background:rgba(255,255,255,180);border:1px solid #e0e0e0;border-radius:13px;padding:0 12px;min-height:40px;selection-background-color:#333333}
QLineEdit:focus{border-color:#777777;background:#ffffff}
QTreeWidget,QListWidget{background:transparent;outline:none;border:none;show-decoration-selected:1}
QTreeWidget::item,QListWidget::item{height:36px;padding:0 5px;border-bottom:1px solid rgba(143,143,143,28)}
QTreeWidget::item:hover,QListWidget::item:hover{background:rgba(255,255,255,160)}
QTreeWidget::item:selected,QListWidget::item:selected{background:#e4e4e4;color:#323232}
QHeaderView,QHeaderView::section{background:transparent;border:none}
QHeaderView::section{background:rgba(201,201,201,56);padding:7px;color:#6b6b6b;font-size:12px}
QProgressBar{border:none;border-radius:3px;background:#e4e4e4;max-height:6px}
QProgressBar::chunk{background:#7d7d7d;border-radius:3px}
QScrollBar:vertical{background:transparent;width:9px}
QScrollBar::handle:vertical{background:#c3c3c3;border-radius:4px;min-height:26px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0}
"""
style+="""
QPushButton#win,QPushButton#nav{background:transparent;min-height:28px;border:0;padding:0 3px;border-radius:11px;font-size:13px}
QPushButton#win:hover,QPushButton#nav:hover{background:#e6e6e6}
QPushButton#account{background:rgba(255,255,255,190);border:1px solid #dedede;border-radius:16px;min-height:32px;font-size:12px;padding:0 10px}
QPushButton#account:hover{background:#eeeeee}
QPushButton:disabled{color:#888888;border-color:#e1e1e1}
QPushButton#tab:checked{background:#ffffff;color:#111111;border-color:#d7d7d7}
QToolTip{background:white;color:#222222;border:1px solid #cccccc;padding:4px}
"""
def size(n):
 for unit in ['B','KiB','MiB','GiB','TiB']:
  if n<1024:return f'{n:.2f} {unit}'
  n/=1024
 return f'{n:.2f} PiB'
def tree(cols):
 t=QTreeWidget();t.setHeaderLabels(cols);t.setUniformRowHeights(True);t.setIndentation(22)
 t.header().setStretchLastSection(False);t.header().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch)
 t.setColumnWidth(1,130);t.setColumnWidth(2,135);t.setAnimated(True)
 return t
C=Qt.CheckState
R=Qt.ItemDataRole.UserRole
class SearchField(QLineEdit):
 def __init__(self):
  super().__init__()
  self.resetButton=QToolButton(self)
  self.resetButton.setIcon(icon('close'))
  self.resetButton.setFixedSize(22,22)
  self.resetButton.setToolTip('清空搜索，返回分享目录')
  self.resetButton.setCursor(Qt.CursorShape.PointingHandCursor)
  self.resetButton.setStyleSheet('QToolButton{border:0;background:transparent;border-radius:10px}QToolButton:hover{background:#e5e5e5}')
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
  painter.setPen(QPen(QColor('#515151'),1.55,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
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
  self.icons=[icon('file','#838383'),icon('folder','#525252')]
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
  return [f for f,_,parents in self.items if f['id'] in self.checked and self.checked.isdisjoint(parents)]
 def reset_items(self,items):
  self.beginResetModel();self.items=items;self.checked.clear();self.endResetModel()
 def append(self,items):
  if not items:return
  n=len(self.items);self.beginInsertRows(QModelIndex(),n,n+len(items)-1);self.items.extend(items);self.endInsertRows()

def scan(share,roots,stop,publish):
 pending=deque();visited=set();batch=[];done=0;errors=[];last=time.monotonic()
 def collect(children,path,parents):
  for f in children:
   if f['id'] in visited:continue
   visited.add(f['id']);batch.append((f,path,parents))
   if f['folder']:pending.append((f['id'],path.rstrip('/')+'/'+f['name'],parents+(f['id'],)))
 collect(roots,'/',())
 def flush():
  nonlocal last,batch
  publish(batch,done,len(pending),len(errors));batch=[];last=time.monotonic()
 flush()
 while pending and not stop():
  key,path,parents=pending.popleft()
  try:
   children=share.ls(key)
  except Exception:
   if stop():break
   errors.append(path)
  else:
   collect(children,path,parents);done+=1
  if time.monotonic()-last>.12 or len(batch)>1500:flush()
 flush()
 return stop(),errors

class Main(QWidget):
 invoke=pyqtSignal(object)
 def __init__(self):
  super().__init__()
  self.work=None;self.batch=uuid.uuid4().hex;self.transferring=False;self.mobile=None
  self.busy=False;self.stop=threading.Event();self.rows=[];self.share=None;self.waitclose=False;self.loaded=set()
  self.invoke.connect(lambda fn:fn(),Qt.ConnectionType.QueuedConnection)
  self.setWindowFlag(Qt.WindowType.FramelessWindowHint,True)
  self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
  self.setMouseTracking(True)
  self.setWindowTitle('PikPak2Thunder  ·  便携版');self.setWindowIcon(QIcon(logo()))
  self.setMinimumSize(945,610);self.resize(1060,770)
  screen=self.screen().availableGeometry();self.resize(min(1060,screen.width()-28),min(770,screen.height()-48))
  l=box(self,True,11);l.setContentsMargins(26,18,26,17)
  h=box(gap=7);l.addLayout(h)
  brand=label('');brand.setPixmap(logo().scaled(195,195,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation));h.addWidget(brand)
  h.addWidget(label('PikPak2Thunder','font-size:20px;font-weight:700;color:#2a2a2a'))
  h.addStretch()
  self.account=button('迅雷 · 未连接',self.account_refresh,'person','account')
  self.account.setToolTip('当前迅雷账号（脱敏） · 点击刷新连接状态')
  h.addWidget(self.account)
  self.net=label('自动代理','color:#555555;font-size:12px')
  h.addWidget(self.net)
  h.addWidget(button("手机访问",lambda:self.mobile and self.mobile.dialog(),None,"nav"))
  self.movebtn=button('授权迁移',self.migrate,'shield','nav')
  self.managebtn=button('OpenList',self.manage,'out','nav')
  h.addWidget(self.movebtn);h.addWidget(self.managebtn)
  for k,title,fn in [('min','最小化',self.showMinimized),('max','最大化',self.toggle_max),('close','关闭',self.close)]:
   b=button('',fn,k,'win');b.setFixedSize(31,31);b.setToolTip(title);b.setAccessibleName(title);h.addWidget(b)
   if k=='max':self.maxbtn=b
  form=Glass();l.addWidget(form);v=box(form,True,10);v.setContentsMargins(22,17,22,21)
  self.link=QLineEdit();self.link.setClearButtonEnabled(True);self.link.setPlaceholderText('粘贴 PikPak 分享链接   https://mypikpak.com/s/…')
  self.link.returnPressed.connect(self.load)
  self.dst=QLineEdit('/稍后看/单个文件');self.dst.setToolTip('输入云盘路径，缺少的文件夹会在转存时创建')
  self.parse=button('解析链接',self.load,'next','blue');self.browse=button('选择目录',self.pick,'folder')
  for title,k,e,b in [('分享链接','link',self.link,self.parse),('单个文件','cloud',self.dst,self.browse)]:
   row=box(gap=11);v.addLayout(row)
   pic=label('');pic.setPixmap(icon(k,'#444444').pixmap(21,21));row.addWidget(pic)
   row.addWidget(label(title,'font-weight:bold;'));row.addWidget(e,1);b.setFixedWidth(125);row.addWidget(b)
  row=box(gap=10);v.addLayout(row);row.addWidget(label('整夹保存   /稍后看/','font-weight:bold'))
  self.custom=QLineEdit();self.custom.setPlaceholderText('留空保留原名 · 单选可改名，多选为共同上级目录')
  row.addWidget(self.custom,1);row.addWidget(button('恢复原名',self.custom.clear))
  content=Glass();l.addWidget(content,1)
  v=box(content,True,10);v.setContentsMargins(17,14,17,16)
  row=box(gap=4);v.addLayout(row)
  self.tabs=[]
  for j,name in enumerate(['分享目录','转存结果']):
   b=button(name,lambda i=j:self.tab(i),None,'tab');b.setCheckable(True);self.tabs.append(b);row.addWidget(b)
  row.addStretch()
  self.find=SearchField();self.find.setPlaceholderText('全局搜索文件或文件夹')
  self.find.setFixedWidth(228);self.find.setStyleSheet('min-height:32px;font-size:13px;padding-left:32px;padding-right:29px;')
  self.find.textChanged.connect(self.filter);row.addWidget(self.find)
  self.all=button('全选',lambda:self.setall(True),None,'flat');self.none=button('清空',lambda:self.setall(False),None,'flat')
  self.erase=button('清空记录',self.clear_results,'trash');self.erase.setToolTip('清除本次列表和重试队列，保留网盘文件和已导出的 CSV')
  self.again=button("重试失败及未处理",self.retry_batch)
  self.export=button('导出结果',self.save,'export')
  for b in [self.all,self.none,self.again,self.erase,self.export]:row.addWidget(b)
  self.stack=QStackedWidget();v.addWidget(self.stack,1)
  self.src=tree(['名称','类型','大小']);self.log=tree(['名称','大小','状态']);self.log.setRootIsDecorated(False);self.log.setColumnWidth(2,300)
  self.src.itemExpanded.connect(self.expand);self.src.itemChanged.connect(self.changed)
  self.stack.addWidget(self.src);self.stack.addWidget(self.log)
  self.blank=QWidget();v=box(self.blank,True,5);v.setContentsMargins(0,0,0,6);v.addStretch()
  self.art=label('');self.art.setPixmap(artwork())
  self.cta=button('从剪贴板解析',self.paste,'clip')
  self.title=label('从分享链接开始','font-size:18px;font-weight:700')
  self.hint=label('解析后可勾选单个文件或整个文件夹','color:#6c6c6c;font-size:13px')
  for w in [self.art,self.title,self.hint,self.cta]:
   if w==self.cta:v.addSpacing(7)
   v.addWidget(w,0,Qt.AlignmentFlag.AlignHCenter)
  v.addStretch();self.stack.addWidget(self.blank)
  foot=Glass();l.addWidget(foot)
  r=box(foot,gap=12);r.setContentsMargins(22,14,20,19)
  sub=box(vertical=True,gap=5);r.addLayout(sub,1)
  self.summary=label('已选 0 项','font-size:15px;font-weight:bold')
  self.msg=label('仅尝试 GCID 秒传，未命中时不下载原文件','font-size:13px;color:#5e5e5e')
  self.msg.setMinimumWidth(0);self.msg.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Preferred)
  self.progress=QProgressBar();self.progress.setTextVisible(False);self.progress.hide()
  for w in (self.summary,self.msg,self.progress):sub.addWidget(w)
  self.halt=button('停止',self.cancel,'stop')
  self.start=button('批量秒传',self.begin,'bolt','blue');self.start.setFixedSize(150,46)
  r.addWidget(self.halt);r.addWidget(self.start)
  self.setup_search();self.tab(0);self.lock(False)
 def resizeEvent(self,e):
  if hasattr(self,'net'):self.net.setVisible(self.width()>965)
  if hasattr(self,'art'):self.art.setVisible(self.height()>=705)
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
  self.work=None;self.batch=uuid.uuid4().hex;self.rows.clear();self.log.clear();self.progress.reset()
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
  p.scale(self.width()/1060,self.height()/770)
  rect=QRectF(0,0,1060,770)
  g=QLinearGradient(0,0,180,770)
  for at,k in [(0,255),(.29,237),(.65,248),(1,230)]:g.setColorAt(at,QColor(k,k,k))
  p.fillRect(rect,g)
  for i in range(3):
   a=QPainterPath();a.moveTo(-120,300+i*180);a.cubicTo(270,880+i*35,730,-125+i*190,1190,115+i*205)
   a.lineTo(1190,1000);a.lineTo(-120,1000);a.closeSubpath()
   g=QLinearGradient(470,300+160*i,530,540+160*i)
   g.setColorAt(0,QColor(185,185,185,50));g.setColorAt(.44,QColor(255,255,255,208));g.setColorAt(1,QColor(255,255,255,5))
   p.fillPath(a,g);p.setPen(QPen(QColor(255,255,255,228),2));p.drawPath(a)
  p.resetTransform();p.setClipping(False);p.setPen(QPen(QColor(205,205,205),1));p.drawPath(shape);p.end()
 def tab(self,j):
  for i,b in enumerate(self.tabs):b.setChecked(i==j)
  for b in [self.find,self.all,self.none]:b.setVisible(j==0)
  self.again.setVisible(j==1);self.erase.setVisible(j==1);self.export.setVisible(j==1);self.result_actions()
  empty=not (self.src if not j else self.log).topLevelItemCount()
  self.stack.setCurrentIndex(3 if j==0 and self.query else (2 if empty else j))
  self.all.setText(('全选当前' if self.scanning else '全选结果') if self.query else '全选')
  self.title.setText('从分享链接开始' if not j else '暂无转存结果')
  self.hint.setText('解析后可勾选单个文件或整个文件夹' if not j else '每个文件的校验结果会显示在这里')
  self.cta.setVisible(j==0)
 def status(self,s):
  self.msg.setText(s);self.msg.setToolTip(s)
 def cancel(self):
  self.after_scan=False;self.stop.set();self.status('正在停止目录扫描…' if self.scanning else '正在停止，等待当前批次核对完成…')
 def closeEvent(self,e):
  if self.busy:self.waitclose=True;self.cancel();e.ignore()
 def lock(self,b):
  if not b and self.transferring:
   self.transferring=False
   if self.mobile:self.mobile.sending=False
  self.busy=b
  for w in (self.movebtn,self.managebtn,self.link,self.dst,self.custom,self.parse,self.browse,self.all,self.none,self.export,self.cta,self.src,self.find):w.setEnabled(not b)
  self.retry.setEnabled(not b);self.view.setEnabled(not b);self.find.setEnabled(not b and bool(self.share));self.all.setEnabled(not b);self.halt.setVisible(b);self.start.setEnabled(not b and bool(self.choices()))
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
  url=self.link.text().strip()
  if not url:self.link.setFocus();self.status('请先输入分享链接');return
  self.indexed=False;self.share=None;self.roots=[];self.indexrows=[];self.hits.reset_items([])
  self.find.clear();self.src.clear();self.loaded.clear();self.count();self.tab(0);self.status('正在解析分享链接…')
  def get():
   s=Share(url,self.stop.is_set);return s,s.root()
  def done(pair):
   self.share,a=pair;self.roots=a;self.find.setEnabled(True);self.net.setText(self.share.mode);self.insert(None,a);self.tab(0)
   if len(a)==1 and a[0]['folder']:self.src.topLevelItem(0).setExpanded(True)
  self.run(get,done)
 def insert(self,parent,items):
  root=parent or self.src.invisibleRootItem()
  tick=parent and parent.checkState(0)==C.Checked
  self.src.blockSignals(True)
  for f in sorted(items,key=lambda i:(not i['folder'],i['name'].casefold())):
   d=f['folder'];item=QTreeWidgetItem(root,[f['name'],'文件夹' if d else '文件','—' if d else size(f['size'])])
   item.setData(0,R,f);item.setToolTip(0,f['name'])
   item.setIcon(0,icon('folder' if d else 'file','#717171' if d else '#8c8c8c'))
   item.setCheckState(0,C.Checked if tick else C.Unchecked)
   if d:item.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator)
  if parent:
   self.loaded.add(parent.data(0,R)['id'])
   if not items:parent.setChildIndicatorPolicy(QTreeWidgetItem.ChildIndicatorPolicy.DontShowIndicatorWhenChildless)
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
  self.debounce=QTimer(self);self.debounce.setSingleShot(True);self.debounce.setInterval(390);self.debounce.timeout.connect(self.search)
  self.find.returnPressed.connect(self.search)
  self.hits=Hits(self);self.view=QTableView();self.view.setModel(self.hits)
  self.view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
  self.view.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
  self.view.setShowGrid(False);self.view.setFrameShape(QFrame.Shape.NoFrame)
  self.view.verticalHeader().hide();self.view.verticalHeader().setDefaultSectionSize(37)
  self.view.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)
  self.view.horizontalHeader().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch)
  self.view.setColumnWidth(1,265);self.view.setColumnWidth(2,74);self.view.setColumnWidth(3,105)
  self.view.setStyleSheet('QTableView{background:transparent;outline:none} QTableView::item{padding:4px;border-bottom:1px solid #eaeaea} QTableView::item:selected{background:#dedede;color:#191919}')
  self.view.setTextElideMode(Qt.TextElideMode.ElideMiddle)
  self.view.doubleClicked.connect(self.hit_toggle)
  panel=QWidget();layout=box(panel,True,4);line=box();layout.addLayout(line)
  self.scanlabel=label('','color:#535353;font-size:13px');line.addWidget(self.scanlabel,1)
  self.retry=button('继续扫描',self.search,None,'flat');line.addWidget(self.retry)
  layout.addWidget(self.view);self.stack.addWidget(panel)
  self.find.setToolTip('搜索整个分享的文件名及文件夹名，空格分隔多个关键词。清空搜索返回目录。')
 def hit_toggle(self,index):
  if index.column()!=0:return
  self.hits.setData(index,C.Unchecked if self.hits.items[index.row()][0]['id'] in self.hits.checked else C.Checked,Qt.ItemDataRole.CheckStateRole)
 def matches(self,rows):
  terms=self.query.split()
  return [r for r in rows if all(t in norm(r[0]['name']) for t in terms)]
 def filter(self,*_):
  self.debounce.stop()
  q=norm(self.find.text())
  if q==self.query:return
  self.query=q
  self.hits.reset_items(self.matches(self.indexrows) if q else [])
  self.tab(0);self.count()
  if not q:
   if self.scanning:self.cancel();self.all.setEnabled(False);self.none.setEnabled(False)
   else:self.status('已返回分享目录，原目录勾选已保留')
   return
  self.retry.hide()
  self.scanlabel.setText('正在查找…')
  self.status('搜索勾选与目录分开，修改关键词会清空搜索勾选')
  if self.indexed or self.scanning:self.show_progress()
  else:self.debounce.start()
 def show_progress(self):
  d,left,err=self.stats
  label='扫描中' if self.scanning else ('扫描完成' if self.indexed else '部分结果')
  self.scanlabel.setText(f'{label}   ·   匹配 {len(self.hits.items)} 项   ·   已读 {d} 个文件夹   ·   已查 {len(self.indexrows)} 项'+(f'   ·   失败 {err}' if err else ''))
  self.retry.setVisible(not self.scanning and not self.indexed)
 def search(self):
  self.debounce.stop()
  if not self.query or self.busy or self.indexed:return
  if not self.share:
   self.scanlabel.setText('请先解析分享链接');return
  self.scanning=True;self.stats=(0,0,0);self.after_scan=False
  self.indexrows=[];self.hits.reset_items([]);self.count();self.show_progress();self.tab(0)
  def update(rows,d,left,err):
   self.indexrows.extend(rows);self.stats=(d,left,err)
   if self.query:self.hits.append(self.matches(rows));self.show_progress()
  def job():
   return scan(self.share,self.roots,self.stop.is_set,lambda *args:self.invoke.emit(lambda:update(*args)))
  def done(pair):
   stopped,errors=pair;self.scanning=False;self.indexed=not stopped and not errors
   self.scanlabel.setToolTip('未读取目录：\n'+'\n'.join(errors[:50]) if errors else '')
   self.show_progress();self.count();self.tab(0)
   self.find.setEnabled(True);self.view.setEnabled(True)
   self.status(('直接勾选搜索结果即可转存，整夹包含所有子项' if self.indexed else '仅显示已扫描部分，可继续扫描') if self.query else '已返回分享目录')
   if self.after_scan and not self.waitclose:
    self.after_scan=False;self.begin()
  self.run(job,done,lambda:done((True,[])))
  self.all.setText('全选当前');self.find.setEnabled(True);self.find.setFocus();self.view.setEnabled(True)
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
  d=QDialog(self);d.setWindowTitle('迅雷授权迁移');d.setMinimumWidth(510)
  l=box(d,True,12,22)
  text=('便携版 OpenList · 本机 15244' if installed() else '首次使用 · 可直接导入加密备份')
  l.addWidget(label(text,'font-weight:bold;font-size:17px'))
  l.addWidget(label('备份包含迅雷账号、密码、设备信息和挂载参数。\n请将口令和备份分开保管，不要在聊天中发送。\n新设备可能仍需短信验证。','color:#585858'))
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
   path=QFileDialog.getSaveFileName(self,'备份请保存在便携包外','迅雷配置-'+time.strftime('%Y%m%d-%H%M')+'.p2tx','加密配置 (*.p2tx)')[0]
  elif mode=='import':
   path=QFileDialog.getOpenFileName(self,'选择加密备份','','加密配置 (*.p2tx)')[0]
  if not path and mode!='init':return
  d=QDialog(self);d.setWindowTitle('配置迁移');d.setMinimumWidth(480);l=box(d,True,10,20)
  if path:l.addWidget(label(Path(path).name,'font-weight:bold'))
  def field(title):
   e=QLineEdit();e.setEchoMode(QLineEdit.EchoMode.Password);e.setPlaceholderText(title);l.addWidget(e);return e
  if mode!='init':
   pw=field('设置独立备份口令，至少 12 位' if export else '输入导出时设置的口令')
   if export:pw2=field('再次输入备份口令')
  if fresh:
   l.addWidget(label('为此电脑的 OpenList 设置管理密码，用户名 admin。\n仅在本机管理挂载时使用，请妥善保存。'))
   adm=field('新的 OpenList 管理密码，至少 12 位');adm2=field('再次输入管理密码')
  if mode=='import':
   l.addWidget(label('仅导入你自己的备份。导入会在本机保存迅雷配置，\n并连接迅雷尝试登录。已有挂载不会被覆盖。'))
  err=label('','color:#4f4f4f');l.addWidget(err)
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
  self.run(job,lambda msg:(self.status(msg),QMessageBox.information(self,'配置迁移',msg),self.account_refresh()))
 def pick(self):
  dlg=QDialog(self);dlg.setWindowTitle('选择迅雷目录');dlg.resize(540,450)
  l=box(dlg,True,10,18);row=box();l.addLayout(row)
  path=label('/稍后看');lst=QListWidget();error=label('');l.addWidget(lst);l.addWidget(error)
  def visit(s):
   if self.busy:return
   error.setText('读取中…');ok.setEnabled(False);lst.clear()
   def display(data):
    path.setText(s);ok.setEnabled(True);error.setText('双击进入文件夹，或选中后确定')
    for n in sorted(i['name'] for i in data.values() if i['is_dir']):lst.addItem(QListWidgetItem(icon('folder','#717171'),n))
   self.run(lambda:Cloud().ls(target(s)),display,lambda:error.setText('读取失败，请检查 OpenList 中的迅雷挂载'))
  def chosen():
   return path.text().rstrip('/')+'/'+lst.currentItem().text() if lst.currentItem() else path.text()
  row.addWidget(button('上一级',lambda:visit(path.text().rsplit('/',1)[0] if path.text()!='/稍后看' else '/稍后看'),'up'));row.addWidget(path,1)
  ok=button('确定',dlg.accept,'folder','blue');l.addWidget(ok)
  lst.itemDoubleClicked.connect(lambda _:visit(chosen()));visit('/稍后看')
  if dlg.exec():self.dst.setText(chosen())
 def begin(self,remote=None):
  remote=isinstance(remote,tuple) and remote
  if not remote and self.scanning and self.query and self.choices():
   self.after_scan=True;self.stop.set()
   for w in [self.find,self.view,self.start,self.all,self.none]:w.setEnabled(False)
   self.status('正在结束搜索，将转存已选项目…');return
  choices,share,destination,custom=remote or (self.choices(),self.share,self.dst.text(),self.custom.text())
  if not choices or self.busy:return
  try:self.work=Batch(share,choices,destination,custom)
  except Problem as e:
   if remote:raise
   self.status(str(e));return
  self.execute_batch()
 def retry_batch(self):
  if self.busy or not self.work or not self.work.pending():return
  batch=self.batch;changes={}
  for p in sorted(self.work.rename):
   name,ok=QInputDialog.getText(self,'修改目标目录名','迅雷拒绝创建 '+p[3:]+'\n输入新名称，留空按原名重试。仅修改本次目标。',text=p.split('/')[-1])
   if not ok or batch!=self.batch or self.busy:return
   changes[p]=name
  try:self.work.remap(changes)
  except Problem as e:self.status(str(e));return
  self.execute_batch()
 def execute_batch(self):
  work=self.work
  self.batch=uuid.uuid4().hex;self.transferring=True
  self.debounce.stop();self.rows=[];self.log.clear();self.tab(1);self.status('正在读取所选项目…')
  offset=0
  def progress(n):
   self.progress.setRange(0,max(1,n));self.progress.setValue(0);self.summary.setText(f'已处理 0 / {n}')
  def record(path,f,s):
   name=f['name'];self.rows.append((s,name,path[3:] or '/',f['size'],f['hash']))
   item=QTreeWidgetItem(self.log,[name,size(f['size']),s]);item.setToolTip(0,path+'/'+name);item.setToolTip(2,s)
   item.setForeground(2,QColor('#585858' if s in ('已校验','已存在') else '#616161'))
   self.stack.setCurrentIndex(1) if self.tabs[1].isChecked() else None;self.log.scrollToItem(item);self.progress.setValue(len(self.rows)-offset)
   self.summary.setText(f'已处理 {len(self.rows)-offset} / {self.progress.maximum()}')
  for previous in work.finished:record(*previous)
  offset=len(self.rows)
  def job():
   return work.run(self.stop.is_set,lambda n:self.invoke.emit(lambda:progress(n)),lambda *args:self.invoke.emit(lambda:record(*args)),Cloud)
  def done(n):
   pending=work.pending()
   self.summary.setText(('已停止' if self.stop.is_set() else '有待重试项目' if pending else '处理完成')+f'   本次 {n} 项')
   counts=Counter(r[0] if r[0] in ('已校验','已存在','目录已就绪','未处理') else '失败' for r in self.rows)
   self.status(('含敏感词的目录可点击「改名并重试」  ·  ' if work.rename else '')+'    '.join(f'{k} {v}' for k,v in counts.items()))
   self.result_actions()
  self.run(job,done)
 def save(self):
  if not self.rows:self.status('暂无结果');return
  path,_=QFileDialog.getSaveFileName(self,'导出结果','秒传结果.csv','CSV (*.csv)')
  if path:
   try:
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
     w=csv.writer(f);w.writerow(['状态','文件名','目标目录','字节','GCID'])
     for r in self.rows:w.writerow(["'"+v if isinstance(v,str) and v.startswith(('=','-','+','@')) else v for v in r])
    self.status('结果已导出')
   except OSError:self.status('无法写入，请关闭占用文件的程序或更换路径')
class GlassStyle(QProxyStyle):
 def drawPrimitive(self,element,option,painter,widget=None):
  if element!=QStyle.PrimitiveElement.PE_IndicatorItemViewItemCheck:
   return super().drawPrimitive(element,option,painter,widget)
  painter.save();painter.setRenderHint(QPainter.RenderHint.Antialiasing)
  painter.translate(QRectF(option.rect).center())
  mixed=option.state & QStyle.StateFlag.State_NoChange
  checked=option.state & QStyle.StateFlag.State_On
  color=QColor('#2a2a2a') if mixed or checked else QColor('#ababab')
  painter.setBrush(color if mixed or checked else QColor(255,255,255,160))
  painter.setPen(QPen(color,1));painter.drawRoundedRect(QRectF(-7,-7,14,14),4,4)
  painter.setPen(QPen(QColor('white'),1.8,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
  if mixed:painter.drawLine(-3,0,3,0)
  elif checked:painter.drawPolyline(QPolygonF([QPointF(-3.6,0),QPointF(-1,2.7),QPointF(3.8,-2.8)]))
  painter.restore()
def app():
 a=QApplication(sys.argv);a.setStyle(GlassStyle('Fusion'));pal=a.palette()
 for role,col in [('Highlight','#363636'),('HighlightedText','#ffffff'),('PlaceholderText','#777777'),('Link','#252525'),('Accent','#303030')]:
  if hasattr(QPalette.ColorRole,role):pal.setColor(getattr(QPalette.ColorRole,role),QColor(col))
 a.setPalette(pal);a.setStyleSheet(style);return a
if __name__=='__main__':
 a=app()
 import tempfile
 singleton=QLockFile(str(Path(tempfile.gettempdir())/'P2T-Portable.lock'))
 if not ('--self-test' in sys.argv) and not singleton.tryLock(100):
  QMessageBox.information(None,'便携版','已有便携版窗口在运行。');sys.exit()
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
  w.mobile=Mobile(w,scan)
  a.aboutToQuit.connect(w.mobile.close)
  threading.Thread(target=w.mobile.start,daemon=True).start()
  w.show()
  if QSystemTrayIcon.isSystemTrayAvailable():
   tray=QSystemTrayIcon(w.windowIcon(),w);tray.setToolTip("PikPak2Thunder · 手机访问")
   menu=QMenu()
   def restore_window():
    w.showNormal();w.raise_();w.activateWindow()
   menu.addAction("显示窗口",restore_window);menu.addAction("手机访问",w.mobile.dialog);menu.addAction("退出",w.close)
   tray.setContextMenu(menu)
   tray.activated.connect(lambda reason:restore_window() if reason==QSystemTrayIcon.ActivationReason.Trigger else None)
   tray.show()
   QShortcut(QKeySequence("Ctrl+M"),w,activated=w.hide)
  if '--pair' in sys.argv:QTimer.singleShot(1300,w.mobile.dialog)
  if '--export' in sys.argv and (installed()):QTimer.singleShot(300,lambda:w.credentials('export'))
  elif not installed():QTimer.singleShot(300,w.migrate)
  else:QTimer.singleShot(0,w.account_refresh)
  sys.exit(a.exec())
