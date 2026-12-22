import skins
from PyQt6.QtWidgets import QMenu,QApplication
from PyQt6.QtCore import Qt,QRectF,QPointF
from PyQt6.QtGui import QPainter,QColor,QPen,QLinearGradient
from panels import light,plate,clay

class ActionMenu(QMenu):
 def __init__(self,parent=None):
  super().__init__(parent)
  self.setWindowFlag(Qt.WindowType.NoDropShadowWindowHint,True)
  self.setWindowFlag(Qt.WindowType.FramelessWindowHint,True)
  self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
  self.setAutoFillBackground(False)
  self.setStyleSheet('QMenu{background:transparent;border:0;padding:9px} QMenu::item{padding:10px 22px 10px 36px;min-width:120px;font-size:15px} QMenu::separator{height:9px}')
  self.setMinimumWidth(208)
 def paintEvent(self,e):
  p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
  day=light();surface(p,self.rect())
  for action in self.actions():
   if not action.isVisible():continue
   rect=self.actionGeometry(action);cy=rect.center().y()
   if action.isSeparator():
    p.setPen(QPen(QColor(132,133,155,85),1));p.drawLine(22,cy,self.width()-22,cy);continue
   if action==self.activeAction():
    if skins.current():skins.surface(p,rect,"selected")
    else:plate(p,rect,12,QColor(232,100,146,45) if day else QColor(255,255,255,32))
   x=rect.left()+13
   if not action.icon().isNull():action.icon().paint(p,x,cy-9,19,19)
   else:
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor('#c36f91' if day else '#b1aaff'));p.drawEllipse(QPointF(x+8,cy),2.4,2.4)
   p.setPen(QColor(('#af3956' if day else '#ffbec1') if action.text()=='退出' else skins.tint('#603c53' if day else '#f6f6ff')))
   p.drawText(rect.adjusted(43,0,-8,0),Qt.AlignmentFlag.AlignVCenter,action.text())
  p.end()
def tray_menu(w,restore,icon):
 m=ActionMenu(w)
 for k,t,fn in [('max','显示窗口',restore),('phone','手机访问',w.mobile.dialog),('list','任务队列',w.queue_dialog),('settings','设置中心',w.settings)]:
  m.addAction(icon(k),t,fn)
 m.addSeparator();m.addAction(icon('close'),'退出',w.close)
 return m

def surface(p,bounds):
  p.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
  p.fillRect(bounds,Qt.GlobalColor.transparent)
  p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
  day=light();r=QRectF(bounds).adjusted(1,1,-1,-1)
  if skins.current():skins.surface(p,r)
  elif day:
   clay(p,r,('#fffefc','#fff3ef','#ffede4'),19)
  else:
   g=QLinearGradient(r.topLeft(),r.bottomRight())
   colors=('#414364','#23333c')
   g.setColorAt(0,QColor(colors[0]));g.setColorAt(1,QColor(colors[1]))
   p.setPen(Qt.PenStyle.NoPen);p.setBrush(g);p.drawRoundedRect(r,19,19)
