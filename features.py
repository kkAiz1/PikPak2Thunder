from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from menus import ActionMenu
from jobs import Jobs
from batch import Batch
from core import *
from panels import Panel,message
from extras import kind,VERSION
import core,updates
THEMES={'aurora':'极光玻璃','clay':'黏土拟物','ocean':'深海薄荷','dusk':'暮光琥珀','paper':'晨雾白'}
SORTS=['默认顺序','名称升序','名称降序','大小升序','大小降序','文件类型']
def category(text):
 if text in ('已校验','目录已就绪'):return '成功'
 if text in ('重复已跳过','已存在'):return '跳过'
 return '失败'
def order(f,n):
 if n in (3,4):return int(f.get('size',0))
 name=[(1,int(t)) if t.isdecimal() and len(t)<18 else (0,t.casefold()) for t in re.split(r'(\d+)',f['name'])]
 return (kind(f),name) if n==5 else name
class FileItem(QTreeWidgetItem):
 def __lt__(self,other):
  a=self.data(0,Qt.ItemDataRole.UserRole);b=other.data(0,Qt.ItemDataRole.UserRole)
  n=self.treeWidget().sortmode
  if a['folder']!=b['folder']:return bool(a['folder'])!=(n in (2,4))
  return order(a,n)<order(b,n)
def btn(title,fn):
 b=QPushButton(title);b.clicked.connect(lambda:fn());return b

import search_index as si
class Features:
 def setup_features(self):
  self.jobs=None;self.draining=False;self.installing=False
  self.src.sortmode=0
  self.sortTimer=QTimer(self);self.sortTimer.setSingleShot(True);self.sortTimer.timeout.connect(self.sort_hits)
  self.sorter.currentIndexChanged.connect(self.sort_files)
  self.outcome.currentIndexChanged.connect(self.filter_results)
  for v in (self.src,self.view,self.log):
   v.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
   v.customContextMenuRequested.connect(lambda pt,v=v:self.popup(v,pt))
  core.DIRECT=self.pref('direct')
  self.sorter.setCurrentIndex(int(self.prefs.value('sort',0)))
  self.queueTimer=QTimer(self);self.queueTimer.timeout.connect(self.pump)
 def pref(self,key,default=False):return self.prefs.value(key,default,type=bool)
 def open_jobs(self,path=None):
  self.jobs=Jobs(path or HOME.parent/'tasks.db')
  self.queueTimer.start(650);self.refresh_jobs()
 def refresh_jobs(self):
  count=len(self.jobs.listing()) if self.jobs else 0
  self.jobsBtn.setText('  任务队列'+(f'  ·  {count}' if count else ''))
 def save_job(self,b,status):
  if self.jobs and hasattr(b,'jid'):
   self.jobs.store(b,status);self.refresh_jobs()
 def remember(self,b,choices,status):
  if self.jobs and hasattr(b.share,'sid'):
   try:self.jobs.add(b,choices,status);self.refresh_jobs()
   except Exception:raise Problem('无法写入任务队列，请检查磁盘权限')
 def enqueue(self,request=None,cross=None):
  choices,share,dest,custom=request or (self.choices(),self.share,self.dst.text(),self.custom.text())
  try:
   need(self.jobs and choices,'请先选择文件或文件夹')
   b=Batch(share,choices,dest,custom);b.cross=self.pref('cross') if cross is None else cross
   self.remember(b,choices,'等待中')
   self.status('已加入队列，可继续添加分享，点击「任务队列」开始')
  except Problem as e:
   if request:raise
   self.status(str(e))
 def queue_action(self,op,i=''):
  need(self.jobs,'队列不可用')
  if op=='start':self.draining=True;self.pump()
  elif op=='pause':
   self.draining=False
   if self.transferring:self.cancel()
  elif op=='remove':
   self.jobs.remove(i)
   if not self.busy and getattr(self.work,'jid','')==i:self.work=None;self.result_actions()
  elif op=='resume':
   need(not self.busy,'请等待当前操作结束')
   b=self.jobs.restore(i,self.stop.is_set)
   self.work=b
   if b.rename:self.retry_batch()
   else:self.execute_batch()
  self.refresh_jobs();return self.jobs.listing()
 def pump(self):
  if not self.draining or self.busy or self.waitclose or self.installing:return
  try:
   nxt=next((j for j in self.jobs.listing() if j['status']=='等待中'),None)
   if nxt:self.queue_action('resume',nxt['id'])
   else:self.draining=False
  except Exception:self.draining=False;self.status('队列暂停，无法读取本地任务')
 def queue_dialog(self):
  d=Panel(self);d.setWindowTitle('任务队列');d.resize(620,420)
  l=QVBoxLayout(d);l.setContentsMargins(22,10,22,20)
  l.addWidget(QLabel('按加入顺序执行。中断或失败的任务请选中后单独继续。'))
  view=QListWidget();l.addWidget(view)
  hint=QLabel();l.addWidget(hint)
  def refresh():
   if not self.jobs:return
   idx=view.currentRow();chosen=view.currentItem().data(Qt.ItemDataRole.UserRole) if view.currentItem() else None;view.clear()
   for j in self.jobs.listing():
    if j['id']==chosen:idx=view.count()
    item=QListWidgetItem(j['status']+'    '+j['title']);item.setData(Qt.ItemDataRole.UserRole,j['id']);view.addItem(item)
   if view.count():view.setCurrentRow(min(max(idx,0),view.count()-1))
   hint.setText(('正在按顺序执行' if self.draining else '共 '+str(view.count())+' 个任务')+'  ·  完成后自动移出队列')
  def act(op):
   item=view.currentItem()
   if op in ('remove','resume') and not item:return
   if op=='remove' and not message(d,'移除任务','只移除本地任务，不删除云盘文件。',True):return
   try:
    self.queue_action(op,item.data(Qt.ItemDataRole.UserRole) if item else '');refresh()
   except Exception as e:message(d,'任务队列',str(e) if isinstance(e,Problem) else '任务操作失败')
  row=QHBoxLayout();l.addLayout(row)
  for title,op in [('开始队列','start'),('暂停','pause'),('继续所选','resume'),('移除','remove')]:row.addWidget(btn(title,lambda v=op:act(v)))
  timer=QTimer(d);timer.timeout.connect(refresh);timer.start(1500);refresh();d.exec();timer.stop();d.deleteLater()
 def sort_hits(self):
  n=self.sorter.currentIndex()
  if n:
   self.hits.beginResetModel();self.hits.items.sort(key=lambda row:order(row[0],n),reverse=n in (2,4));self.hits.endResetModel()
  elif self.query:
   self.hits.beginResetModel();self.hits.items=self.matches(self.indexrows);self.hits.endResetModel()
 def sort_files(self,*_):
  n=self.sorter.currentIndex();self.src.sortmode=n
  self.prefs.setValue('sort',n)
  self.src.sortItems(0,Qt.SortOrder.DescendingOrder if n in (2,4) else Qt.SortOrder.AscendingOrder);self.sort_hits()
 def filter_results(self,*_):
  name=self.outcome.currentText()
  for i in range(self.log.topLevelItemCount()):
   item=self.log.topLevelItem(i);item.setHidden(self.outcome.currentIndex()>0 and category(item.text(2))!=name)
 def popup(self,v,pt):
  idx=v.indexAt(pt)
  if not idx.isValid():return
  menu=ActionMenu(self)
  def copy(title,value):menu.addAction(title,lambda:QApplication.clipboard().setText(value))
  if v is self.log:
   status,name,path,sz,h=self.rows[idx.row()];copy('复制文件名',name);copy('复制目标目录',path);copy('复制状态',status)
  else:
   f=v.itemAt(pt).data(0,Qt.ItemDataRole.UserRole) if v is self.src else self.hits.items[idx.row()][0]
   h=f.get('hash','');copy('复制名称',f['name'])
   if v is self.view:copy('复制所在目录',self.hits.items[idx.row()][1])
   if not self.busy:
    if v is self.src:
     item=v.itemAt(pt)
     menu.addAction('切换勾选',lambda:item.setCheckState(0,Qt.CheckState.Unchecked if item.checkState(0)==Qt.CheckState.Checked else Qt.CheckState.Checked))
     if f['folder']:menu.addAction('展开或折叠',lambda:item.setExpanded(not item.isExpanded()))
    else:menu.addAction('切换勾选',lambda:self.hit_toggle(idx.siblingAtColumn(0)))
    menu.addAction('单独加入队列',lambda:self.enqueue_one(f))
  if h:copy('复制 GCID',h)
  menu.exec(v.viewport().mapToGlobal(pt));menu.deleteLater()
 def enqueue_one(self,f):
  try:self.enqueue(([f],self.share,self.dst.text(),self.custom.text()))
  except Problem as e:self.status(str(e))
 def settings(self):
  d=Panel(self);d.setWindowTitle('设置中心');d.setMinimumWidth(520)
  l=QVBoxLayout(d);l.setContentsMargins(24,10,24,20);l.setSpacing(10)
  themes=type(self.types)();themes.setFixedSize(116,36);themes.setStyleSheet(self.types.styleSheet());themes.addItems(THEMES.values());themes.setCurrentText(THEMES[self.theme]);themeRow=QHBoxLayout();themeRow.addWidget(QLabel("界面主题"));themeRow.addStretch();themeRow.addWidget(themes);l.addLayout(themeRow)
  l.addSpacing(4);toggles={}
  for key,title,default in [('dense','紧凑列表',False),('cross','跨目录去重 · 扫描整个「稍后看」，耗时更长',False),('direct','解析分享时直连，不使用系统代理（下次解析生效）',False),('preload','解析后在后台预加载目录',True),('persistentSearch','持久化搜索索引 · 加密缓存 24 小时，关闭即清除',False),('updates','启动时及每天检查 GitHub 更新',True)]:
   c=QCheckBox(title);c.setChecked(self.pref(key,default));l.addWidget(c);toggles[key]=c
  l.addSpacing(5)
  note=QLabel('清除缓存会保留收藏和任务。')
  note.setStyleSheet('font-size:14px')
  l.addWidget(note)
  d.setWindowTitle('设置中心  ·  v'+VERSION)
  def clear():
   if self.busy or self.preloading or self.mobile and self.mobile.reading:
    message(d,'缓存','请先停止预加载并等待任务结束');return
   si.clear('desktop')
   if self.share:self.share.cache.clear()
   self.types.setCurrentIndex(0);self.find.clear();self.debounce.stop();self.indexrows=[];self.indexed=False;self.hits.reset_items([])
   self.loaded.clear();self.src.clear();self.share=None;self.roots=[];self.preloadBtn.hide();self.lock(False);self.tab(0)
   if self.mobile:
    with self.mobile.lock:
     if getattr(self.mobile,'share',None):self.mobile.share.cache.clear()
     self.mobile.index=[];self.mobile.items={};self.mobile.ver='';self.mobile.complete=False;self.mobile.roots=[];self.mobile.share=None
   self.status('缓存已清空，请重新解析链接');d.accept()
  row=QHBoxLayout();l.addLayout(row);row.addWidget(btn('清除缓存',clear));row.addWidget(btn('检查更新',lambda:(d.accept(),self.check_update(True))))
  def apply():
   enabled=toggles['persistentSearch'].isChecked()
   if enabled!=self.pref('persistentSearch'):
    if not enabled:si.clear('desktop')
    if self.share:si.configure(self.share,'desktop',enabled)
   for k,c in toggles.items():self.prefs.setValue(k,c.isChecked())
   core.DIRECT=self.pref('direct');self.set_theme(list(THEMES)[themes.currentIndex()]);d.accept()
  l.addWidget(btn('保存设置',apply));d.exec();d.deleteLater()
 def upgrade(self):
  if self.busy or self.draining:return self.status('请先暂停队列并等待任务结束')
  tag=self.new_version
  if not message(self,'安装更新',f'下载并校验 v{tag}，在旁边新建版本目录并启动，保留旧版和配置。',True,'下载并安装'):return
  if self.busy:return
  self.installing=True;self.draining=False;self.status('正在下载和校验新版…')
  def done(exe):
   self.installing=False
   env=os.environ.copy();env['PYINSTALLER_RESET_ENVIRONMENT']='1'
   try:subprocess.Popen([str(exe),'--after-update'],cwd=exe.parent,env=env)
   except OSError:self.status('新版已安装，请从新目录启动');return
   self.close()
  self.run(lambda:updates.install(tag,self.stop.is_set),done,lambda:setattr(self,'installing',False))
