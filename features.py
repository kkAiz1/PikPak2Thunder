from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from menus import ActionMenu
from jobs import Jobs,seal,unseal
from batch import Batch
from core import *
from panels import Panel,message,Field
from extras import kind,VERSION
import core,updates
from skins import THEMES
SORTS=['默认顺序','名称升序','名称降序','大小升序','大小降序','文件类型']
def category(text):
 if text in ('已校验','目录已就绪'):return '成功'
 if text in ('重复已跳过','已存在'):return '跳过'
 return '失败'
def status_visible(text,mode):
 if mode=='未提交':return text.startswith('未提交') or text=='未处理'
 if mode=='未命中':return '未命中' in text
 if mode=='待确认':return '未确认' in text or '核验失败' in text or '校验异常' in text
 return mode=='全部结果' or category(text)==mode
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
 def saved_words(self):
  try:return unseal(bytes(self.prefs.value('wordLibrary')))
  except Exception:return dict(text='',auto=False)
 def word_dialog(self):
  d=Panel(self);d.setWindowTitle('常用排除词库');d.setMinimumWidth(450)
  v=QVBoxLayout(d);v.setContentsMargins(22,8,22,20);v.setSpacing(13)
  v.addWidget(QLabel('按空格、逗号或换行分隔，保存时自动去重。'))
  old=self.saved_words();entry=QPlainTextEdit(old['text']);entry.setPlaceholderText('例如：预告 花絮 样片')
  entry.setFixedHeight(118);entry.setStyleSheet('background:rgba(145,145,160,32);border:1px solid rgba(145,145,160,80);border-radius:12px;padding:9px;')
  v.addWidget(entry);auto=QCheckBox('解析新分享时自动应用');auto.setChecked(old['auto']);v.addWidget(auto)
  def merge():entry.setPlainText(' '.join(si.terms(entry.toPlainText()+' '+self.exclude.text())))
  def save(apply):
   value=' '.join(si.terms(entry.toPlainText()))
   try:
    self.prefs.setValue('wordLibrary',QByteArray(seal(dict(text=value,auto=auto.isChecked()))));self.prefs.sync()
    if self.prefs.status()!=QSettings.Status.NoError:raise OSError()
   except Exception:message(d,'保存失败','无法保存词库，请检查本机配置目录。');return
   if apply:self.exclude.setText(value)
   d.accept()
  row=QHBoxLayout();v.addLayout(row)
  for name,fn in [('加入当前词',merge),('清空',entry.clear),('保存',lambda:save(False)),('保存并应用',lambda:save(True))]:row.addWidget(btn(name,fn))
  d.exec();d.deleteLater()
 def size_dialog(self):
  d=Panel(self);d.setWindowTitle('文件大小');d.setMinimumWidth(430)
  v=QVBoxLayout(d);v.setContentsMargins(22,8,22,20);v.setSpacing(14)
  v.addWidget(QLabel('含上下限，留空不限。启用后只显示文件。'))
  row=QHBoxLayout();v.addLayout(row)
  lo,hi,unit=self.range_input
  a,b=Field(lo),Field(hi);units=type(self.types)();units.setFixedSize(116,36);units.addItems(['MiB','GiB']);units.setCurrentIndex(unit)
  for w,t in [(a,'最小值'),(b,'最大值')]:
   w.setPlaceholderText(t);w.setMinimumHeight(36);w.setMaximumWidth(130);w.setStyleSheet('padding:0 10px');row.addWidget(w)
  row.addWidget(units)
  hint=QLabel('1 GiB = 1024 MiB');v.addWidget(hint)
  def apply():
   from decimal import Decimal,ROUND_CEILING,ROUND_FLOOR
   x,y=a.text().strip(),b.text().strip();u=units.currentIndex();scale=1024**(2+u)
   if any(t and not re.fullmatch(r'(?:[0-9]{1,9}(?:[.][0-9]{0,6})?|[.][0-9]{1,6})',t) for t in (x,y)):
    hint.setText('请输入非负数字，最多 6 位小数');return
   low=int((Decimal(x or '0')*scale).to_integral_value(rounding=ROUND_CEILING))
   high=int((Decimal(y)*scale).to_integral_value(rounding=ROUND_FLOOR)) if y else None
   if high is not None and high<low:hint.setText('最大值不能小于最小值');return
   self.range_input=(x,y,u);self.bounds=(low,high) if x or y else None
   self.sizeBtn.setText('大小 · 已筛选' if self.bounds else '文件大小')
   self.sizeBtn.setToolTip((x or '0')+' – '+(y or '不限')+' '+units.currentText())
   d.accept();self.filter()
  def reset():a.clear();b.clear();apply()
  actions=QHBoxLayout();v.addLayout(actions);actions.addWidget(btn('取消大小限制',reset));actions.addWidget(btn('应用范围',apply))
  d.exec();d.deleteLater()
 def update_stats(self):
  s=self.metrics;attempts=s['ok']+s['failed']
  rate=f"{s['ok']*100/attempts:.1f}%" if attempts else '—'
  self.statsLine.setText(f"成功 {s['ok']}   ·   失败 {s['failed']}   ·   跳过 {s['skip']}   ·   未处理 {s['pending']}   ·   成功率 {rate}")
  self.volumeLine.setText(f"本批新增 {self.pretty_size(s['bytes'])}    ·    累计成功 {self.lifetime['ok']} 个文件，{self.pretty_size(self.lifetime['bytes'])}")
 def save_totals(self):
  if getattr(self,'private_session',False):return
  self.prefs.setValue('verifiedCount',str(self.lifetime['ok']));self.prefs.setValue('verifiedBytes',str(self.lifetime['bytes']));self.prefs.sync()
 def reset_totals(self):
  if self.transferring:return self.status('请等待任务结束')
  if message(self,'清零累计统计','仅清零累计成功数和容量，保留当前结果及云盘文件。',True,'清零'):
   self.lifetime=dict(ok=0,bytes=0);self.save_totals();self.update_stats()
 def measure(self,status,amount,replay=False):
  key={'已校验':'ok','已存在':'skip','重复已跳过':'skip','未处理':'pending'}.get(status,'failed')
  if status!='目录已就绪':self.metrics[key]+=1
  if key=='ok':
   self.metrics['bytes']+=amount
   if not replay:
    self.lifetime['ok']+=1;self.lifetime['bytes']+=amount
  if not self.metricsTimer.isActive():self.metricsTimer.start(140)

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
 def enqueue(self,request=None,cross=None,excluded=()):
  choices,share,dest,custom=request or (self.choices(),self.share,self.dst.text(),self.custom.text())
  try:
   need(self.jobs and choices,'请先选择文件或文件夹')
   if not request:
    choices=self.plan_names(choices)
    if not choices:return
   b=Batch(share,choices,dest,custom,excluded if request else self.excluded);b.cross=self.pref('cross') if cross is None else cross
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
   item=self.log.topLevelItem(i);item.setHidden(not status_visible(item.text(2),name))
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
  try:self.enqueue(([f],self.share,self.dst.text(),self.custom.text()),excluded=self.excluded)
  except Problem as e:self.status(str(e))
 def move_index(self):
  from panels import Files
  from index_move import export_index,import_index
  if self.busy or self.preloading:return message(self,'索引迁移','请先等待当前操作完成。')
  d=Panel(self);d.setWindowTitle('索引迁移');d.setMinimumWidth(505)
  l=QVBoxLayout(d);l.setContentsMargins(24,10,24,20);l.setSpacing(13)
  l.addWidget(QLabel('导出一份完整索引，或在新电脑导入 .p2ti 备份。'))
  group=QHBoxLayout();l.addLayout(group)
  mode=type(self.types)();mode.addItems(['加密导出','导入缓存']);mode.setFixedSize(130,38);group.addWidget(mode)
  entries=sorted([*si.directory.glob('pinned-*.idx'),*si.directory.glob('desktop-*.idx')],key=lambda p:p.stat().st_mtime,reverse=True)
  active=si.location(self.share,'pinned').stem.split('-')[-1] if getattr(self.share,'sid',None) else ''
  entries.sort(key=lambda p:not bool(active and p.stem.endswith(active)))
  pick=type(self.types)();pick.setFixedSize(145,38)
  pick.addItems([('固定' if p.name.startswith('pinned') else '桌面')+' #'+str(i+1) for i,p in enumerate(entries)])
  group.addWidget(pick);group.addStretch()
  info=QLabel();info.setWordWrap(True);l.addWidget(info)
  password=Field();repeat=Field()
  for field in (password,repeat):
   field.setEchoMode(QLineEdit.EchoMode.Password);l.addWidget(field)
  repeat.setPlaceholderText('再次输入备份口令')
  hint=QLabel('仅迁移目录和文件元数据。请妥善保管口令，遗失无法恢复。');hint.setWordWrap(True);l.addWidget(hint)
  go=btn('下一步',lambda:accept());go.setObjectName('blue');l.addWidget(go)
  def update():
   saving=mode.currentIndex()==0
   pick.setVisible(saving);repeat.setVisible(saving);go.setEnabled(not saving or bool(entries))
   password.setPlaceholderText('设置独立口令，至少 12 位' if saving else '输入导出时设置的口令')
   if saving and entries:
    p=entries[pick.currentIndex()];st=p.stat()
    info.setText(('当前分享 · ' if active and p.stem.endswith(active) else '')+time.strftime('%Y-%m-%d %H:%M',time.localtime(st.st_mtime))+f' · {st.st_size/1048576:.1f} MiB · '+p.stem.split('-')[1][:8])
   else:info.setText('暂无完整索引，请先在设置中开启持久化并完成扫描。' if saving else '仅导入自己的备份。导入后解析同一链接即可复用，手机也可使用。')
   go.setText('选择导出位置' if saving else '选择备份文件')
  def accept():
   if len(password.text().strip())<12:return hint.setText('备份口令至少 12 位。')
   if not mode.currentIndex() and password.text()!=repeat.text():return hint.setText('两次口令不一致。')
   d.accept()
  mode.currentIndexChanged.connect(update);pick.currentIndexChanged.connect(update)
  if not entries:mode.setCurrentIndex(1)
  update()
  ok=d.exec();pw=password.text();password.clear();repeat.clear();saving=mode.currentIndex()==0;idx=pick.currentIndex();d.deleteLater()
  if not ok:return
  kind='加密搜索索引 (*.p2ti)'
  dest=Files.getSaveFileName(self,'导出加密索引',time.strftime('搜索索引-%Y%m%d-%H%M.p2ti'),kind)[0] if saving else Files.getOpenFileName(self,'导入加密索引','',kind)[0]
  if not dest:return
  def start(approve=False):
   self.status('正在加密导出索引…' if saving else '正在验证并导入索引…')
   self.run(lambda:export_index(entries[idx],Path(dest),pw,self.stop.is_set) if saving else import_index(Path(dest),pw,self.stop.is_set,approve),done)
  def done(count):
   if count is None:
    if message(self,'替换固定索引','这份分享已有固定索引。确认用备份替换？',True,'替换'):start(True)
    else:self.status('已保留原索引')
   else:message(self,'索引迁移',f'已导出 {count:,} 项，请将 .p2ti 文件带到另一台电脑。' if saving else f'已导入 {count:,} 项。重新解析对应分享即可使用。')
  start()

 def settings(self):
  d=Panel(self);d.setWindowTitle('设置中心');d.setMinimumWidth(520)
  l=QVBoxLayout(d);l.setContentsMargins(24,10,24,20);l.setSpacing(10)
  themes=type(self.types)();themes.setFixedSize(148,36);themes.setStyleSheet(self.types.styleSheet());themes.addItems(THEMES.values());themes.setCurrentText(THEMES[self.theme]);themeRow=QHBoxLayout();themeRow.addWidget(QLabel("界面主题"));themeRow.addStretch();themeRow.addWidget(themes);l.addLayout(themeRow)
  l.addSpacing(4);toggles={}
  for key,title,default in [('dense','紧凑列表',False),('covers','视频封面 · 仅按需加载图片，不保存到磁盘',False),('cross','跨目录去重 · 扫描整个「稍后看」，耗时更长',False),('direct','解析分享时直连，不使用系统代理（下次解析生效）',False),('preload','解析后在后台预加载目录',True),('persistentSearch','持久化搜索索引 · 加密缓存 24 小时，关闭即清除',False),('updates','启动时及每天检查 GitHub 更新',True)]:
   c=QCheckBox(title);c.setChecked(self.pref(key,default));l.addWidget(c);toggles[key]=c
  l.addSpacing(5)
  note=QLabel('清除普通缓存会保留固定索引、收藏和任务。')
  if si.pinned(self.share):
   def rebuild():
    if self.busy or self.preloading:return message(d,'固定索引','请等待当前操作结束。')
    url='https://mypikpak.com/s/'+self.share.sid+('/'+self.share.sub if self.share.sub else '')
    d.accept();self.rebuild_url=url;self.link.setText(url);self.load()
   def forget():
    if not message(d,'移除固定索引','仅删除该分享的电脑加密索引，下次解析时生效。',True,'移除'):return
    with si.guard:
     si.generation['pinned']=si.generation.get('pinned',0)+1
     si.location(self.share,'pinned').unlink(missing_ok=True)
    d.accept();self.status('已移除固定索引')
   pins=QHBoxLayout();l.addLayout(pins)
   pins.addWidget(btn('重建当前固定索引',rebuild));pins.addWidget(btn('移除当前固定索引',forget))
  note.setStyleSheet('font-size:14px')
  l.addWidget(note)
  d.setWindowTitle('设置中心  ·  v'+VERSION)
  def clear():
   if self.busy or self.preloading or self.mobile and self.mobile.reading:
    message(d,'缓存','请先停止预加载并等待任务结束');return
   si.clear('desktop')
   if self.share:self.share.cache.clear()
   self.bounds=None;self.range_input=('','',0);self.sizeBtn.setText('文件大小');self.sizeBtn.setToolTip('')
   self.types.setCurrentIndex(0);self.find.clear();self.exclude.clear();self.debounce.stop();self.indexrows=[];self.indexed=False;self.hits.reset_items([])
   self.loaded.clear();self.src.clear();self.share=None;self.roots=[];self.preloadBtn.hide();self.lock(False);self.tab(0)
   if self.mobile:
    with self.mobile.lock:
     if getattr(self.mobile,'share',None):self.mobile.share.cache.clear()
     self.mobile.index=[];self.mobile.by_path={};self.mobile.items={};self.mobile.ver='';self.mobile.complete=False;self.mobile.roots=[];self.mobile.share=None
   self.status('缓存已清空，请重新解析链接');d.accept()
  row=QHBoxLayout();l.addLayout(row);row.addWidget(btn('清除缓存',clear));row.addWidget(btn('索引迁移',lambda:(d.accept(),self.move_index())));row.addWidget(btn('检查更新',lambda:(d.accept(),self.check_update(True))))
  def apply():
   enabled=toggles['persistentSearch'].isChecked()
   if enabled!=self.pref('persistentSearch'):
    if not enabled:si.clear('desktop')
    if self.share:si.configure(self.share,'desktop',enabled)
   for k,c in toggles.items():self.prefs.setValue(k,c.isChecked())
   core.DIRECT=self.pref('direct');self.set_theme(list(THEMES)[themes.currentIndex()]);d.accept()
  l.addWidget(btn('保存设置',apply));d.exec();d.deleteLater()
 def upgrade(self,direct=False):
  if self.busy or self.draining:return self.status('请先暂停队列并等待任务结束')
  tag=self.new_version
  if not direct and not message(self,'安装更新',f'下载并校验 v{tag}，在旁边新建版本目录并启动，保留旧版和配置。',True,'下载并安装'):return
  private=getattr(getattr(self.mobile,'private',None),'w',None)
  if self.busy or self.draining or (private and (private.busy or private.draining)):
   return self.status('请等待电脑和手机任务结束后再更新')
  self.versionBtn.setEnabled(False);self.versionBtn.setText('  更新中…')
  def failed():
   self.installing=False;self.new_version=''
   self.versionBtn.setEnabled(True);self.versionBtn.setText('  检查更新')
  self.installing=True;self.draining=False;self.status('正在下载和校验新版…')
  def done(exe):
   self.installing=False
   env=os.environ.copy();env['PYINSTALLER_RESET_ENVIRONMENT']='1'
   try:subprocess.Popen([str(exe),'--after-update'],cwd=exe.parent,env=env)
   except OSError:failed();self.status('新版已安装，请从新目录启动');return
   self.close()
  self.run(lambda:updates.install(tag,self.stop.is_set),done,failed)
