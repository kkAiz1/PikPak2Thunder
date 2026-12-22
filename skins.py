from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QColor,QLinearGradient,QPen,QPainter,QRadialGradient
from PyQt6.QtCore import Qt,QRectF,QPointF,QByteArray
from collections import namedtuple
THEMES={'aurora':'极光玻璃','clay':'黏土拟物','riso':'孔版印刷','finance':'暗夜金融','dispatch':'极简调度台','kangaroo':'袋鼠设计','pond':'闲鱼鱼塘'}
Palette=namedtuple('Palette','base card field ink sub edge main on accent focus selected radius')
skins={
'riso':Palette('#f3e9d6','#fff9ee','#fffdf5','#142459','#414e73','#22366a','#ff48b0','#111943','#0875ab','#193769','#ffcee4',4),
'finance':Palette('#0c0e11','#191b20','#25272e','#fafbff','#c0c6d2','#414550','#087aba','#ffffff','#653aff','#68cef9','#233650',19),
'dispatch':Palette('#e6e6e6','#ffffff','#f1f1f1','#101010','#505050','#cccccc','#080808','#ffffff','#505050','#111111','#e1e1e1',17),
'kangaroo':Palette('#fff8d9','#ffffff','#fffef9','#171610','#605737','#e8c83d','#ffd100','#171200','#ffbc00','#825100','#ffed93',18),
'pond':Palette('#fffce4','#ffffff','#ffffff','#212121','#4d5148','#222222','#202020','#ffea00','#00b956','#00793c','#ffec00',19)}
def key():return QApplication.instance().property('look')
def current():return skins.get(key())
def tint(default,role='ink'):return getattr(current(),role,default)
def surface(p,rect,role='card',circle=False,active=False,focus=False):
 s=current();k=key();r=QRectF(rect).adjusted(1.2,1.2,-1.2,-1.2)
 p.save();p.setRenderHint(QPainter.RenderHint.Antialiasing)
 rad=min(r.height()/2, s.radius if role=='card' or k=='riso' else 26)
 def draw(box):
  if circle:
   a=min(box.width(),box.height())/2;p.drawEllipse(box.center(),a,a)
  else:p.drawRoundedRect(box,rad,rad)
 if role=='card' and k in ('pond','riso'):
  r.adjust(0,0,-3,-3);p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor('#ffe900' if k=='pond' else '#ff91c7'));draw(r.translated(3,3))
 fill=QColor(getattr(s,role))
 if active:fill=fill.lighter(124) if k=='finance' else fill.darker(106)
 if role=='main' and k=='finance':
  fill=QLinearGradient(r.topLeft(),r.bottomRight());fill.setColorAt(0,QColor('#008fc9'));fill.setColorAt(1,QColor('#5935ed'))

 edge=s.focus if focus else s.edge
 pen=QPen(QColor(edge),1.65 if focus or k in ('riso','pond') else 1)

 if not focus and (role=='selected' or role=='main' and k!='riso' or k=='dispatch' and role in ('field','card')):pen=Qt.PenStyle.NoPen
 p.setPen(pen);p.setBrush(fill);draw(r);p.restore()
def background(p,shape,w,h):
 s=current();p.fillPath(shape,QColor(s.base))
 if key()=='riso':
  p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor('#4bff479c'))
  for x in range(4,w,9):
   for y in range(4,h,9):p.drawEllipse(QPointF(x,y),1.2,1.2)
 elif key() in ('kangaroo','finance','dispatch'):
  g=QRadialGradient(QPointF(w*.86,h*.06),w*.8)
  g.setColorAt(0,QColor({'kangaroo':'#ffdf60','finance':'#162336','dispatch':'#ffffff'}[key()]));g.setColorAt(1,QColor(s.base));p.fillPath(shape,g)
def svg(data):
 s=current()
 if not s:return data
 text=bytes(data).decode()
 for a,b in zip(('#af9aff','#7762f1','#3ccac8','#ece9ff','#a7beff','#60e0d6','#a499ff','#7468ff'),(s.main,s.main,s.accent,s.field,s.main,s.accent,s.main,s.accent)):text=text.replace(a,b)
 return QByteArray(text.replace('#443999',s.ink).replace('stroke="white"','stroke="'+s.on+'"').encode())
def css():
 s=current()
 if not s:return ''
 return f"""
 QWidget,QLabel,QLineEdit,QPushButton,QPushButton#account,QPushButton#flat,QPushButton#round,QPushButton#win,QAbstractItemView,QComboBox,QMenu,QToolTip{{color:{s.ink}}}
 QPushButton#blue,QDialog QPushButton#blue{{color:{s.on};background:{s.main}}}
 QDialog QPushButton,QMenu,QToolTip{{background:{s.field};color:{s.ink}}}
 QDialog QPushButton:hover,QAbstractItemView::item:hover{{background:{s.selected}}}
 QHeaderView::section{{color:{s.sub};border-bottom:1px solid {s.edge}}}
 QTreeWidget::item,QListWidget::item{{border-bottom:1px solid {s.field}}}
 QAbstractItemView,QLineEdit{{selection-background-color:{s.selected};selection-color:{s.ink}}}
 QTreeWidget::item:selected,QTableView::item:selected,QListWidget::item:selected,QTreeWidget::item:hover,QTableView::item:hover,QListWidget::item:hover{{background:{s.selected};color:{s.ink}}}
 QProgressBar{{background:{s.field}}}QProgressBar::chunk{{background:{s.accent if key()=='pond' else s.main}}}
 QScrollBar::handle:vertical{{background:{s.edge}}}
 QPushButton:disabled,QPushButton#blue:disabled{{color:{s.sub}}}
 """
