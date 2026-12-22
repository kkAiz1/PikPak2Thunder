from mobile_sessions import Sessions
from core import *
from panels import Panel,message
from jobs import pairing
import search_index as si
from batch import under
from extras import KINDS,accepts,mark
from concurrent.futures import Future
from secrets import token_urlsafe,compare_digest
from PyQt6.QtWidgets import QCheckBox,QDialog,QVBoxLayout,QLabel,QPushButton,QApplication
from PyQt6.QtCore import Qt,QTimer
from PyQt6.QtGui import QPixmap
import qrcode,io,unicodedata
def folded(s):return unicodedata.normalize("NFKC",s).casefold().strip()

TS=Path(os.environ['ProgramFiles'])/'Tailscale/tailscale.exe'
def ts(*args):
 return json.loads(subprocess.check_output([TS,*args,'--json'],timeout=6,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW))

class Mobile:
 def __init__(self,w,scan):
  self.w=w;self.scan=scan;self.run_id=token_urlsafe(12)
  self.key=token_urlsafe(32);self.lock=threading.RLock();self.seen_hash=set();self.folders=0;self.progress=0
  self.ver='';self.items={};self.index=[];self.by_path={};self.note='';self.complete=False
  self.abort=threading.Event();self.reading=False;self.sending=False
  self.server=self.proc=None;self.url='';self.info='正在连接 Tailscale…';self.closed=threading.Event();self.wake=threading.Event();self.launched=False
 def setup_isolation(self):
  # Separate UI state, scan index, retry data and in-memory queue.
  worker=type(self.w)();worker.private_session=True;worker.lifetime=dict(ok=0,bytes=0)
  worker.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
  worker.open_jobs(':memory:')
  worker.favs=None
  self.private=worker.mobile=Mobile(worker,self.scan)
  self.private.desktop=self.w
  import recovered
  try:recovered.restore(worker)
  except Exception:worker.status('加密记录暂时无法恢复，原文件已保留')
 def dispatch(self,d):
  need(not getattr(self.w,'installing',False),'电脑正在更新，请稍后重连')
  if d.get('sync') is True:return self.api(d)
  need(d.get('op')!='favorites','请刷新手机页面后使用本机收藏')
  return self.private.api(d)
 def persist(self,rotate=False):
  self.key=pairing(HOME.parent/'mobile.dpapi',rotate)
 def gui(self,fn):
  result=Future()
  def call():
   if not result.set_running_or_notify_cancel():return
   try:result.set_result(fn())
   except Exception as e:result.set_exception(e)
  self.w.invoke.emit(call)
  try:return result.result(10)
  except TimeoutError:result.cancel();raise Problem('电脑端繁忙，请刷新')
 def add(self,rows):
  for f,path,parents in rows:
   if f['id'] in self.items:continue
   mark(f,self.seen_hash)
   f['_search']=folded(f['name'])
   self.folders+=int(f['folder']);self.items[f['id']]=(f,parents)
   self.by_path.setdefault(path,[]).append(len(self.index))
   self.index.append([f['id'],f['name'],f['folder'],f['size'],path])
 def validate_pin(self,share,roots,url):
  signature=[si.fields(f) for f in roots]
  self.loaded_at=time.monotonic()
  share.checking=True
  def validate():
   try:
    live=Share(url);current=live.root()
    if signature!=[si.fields(f) for f in current]:raise Problem('目录已变化')
    if not hasattr(live,"headers"):return
    with share.guard:
     share.headers=live.headers;share.dev=live.dev;share.code=live.code;share.expire=live.expire
   except Exception:share.invalid=True
   finally:share.checking=False
  threading.Thread(target=validate,daemon=True).start()
 def api(self,d):
  w=self.w;op=d['op']
  scope='private' if hasattr(self,'desktop') else 'shared'
  if op=='cover':
   import base64
   from covers import get,kind
   k=d.get('id')
   with self.lock:
    need(self.ver and self.ver==d.get('ver') and isinstance(k,str) and k in self.items,'请刷新分享')
    sh=self.share;f=self.items[k][0]
   if kind(f)!='视频':return {}
   for _ in range(120):
    if not getattr(sh,'checking',False):break
    time.sleep(.1)
   if self.ver!=d.get('ver') or getattr(sh,'checking',False) or getattr(sh,'invalid',False):return {}
   data=get(sh,k)
   return dict(image=base64.b64encode(data).decode('ascii')) if data and self.ver==d.get('ver') else {}
  if op=='forgetIndex':
   si.clear(scope)
   return {}
  if op=='queue':
   def manage():
    action=d.get('action','list');jid=d.get('id','')
    need(action in ('list','start','pause','resume','remove'),'任务操作无效')
    if action=='resume':
     need(not w.busy,'桌面忙')
     b=w.jobs.restore(jid,w.stop.is_set)
     if b.rename and 'changes' not in d:return dict(rename=sorted(b.rename),suggestions=b.suggestions())
     b.remap(d.get('changes',{}));w.work=b;w.execute_batch()
    elif action!='list':w.queue_action(action,jid)
    return dict(jobs=w.jobs.listing() if w.jobs else [],active=w.draining)
   return self.gui(manage)
  if op=='favorites':
   return dict(entries=w.favs.edit(d.get('action','list'),d.get('url',''),d.get('name','')))
  if op=='archive' and scope=='private':
   import recovered
   from jobs import unseal
   need(recovered.path.exists(),'未找到已保存记录')
   if d.get('remove') is True:
    need(not w.busy,'请等待本批任务结束')
    recovered.path.unlink()
    if getattr(w.work,'recovered',False):w.work.recovered=False
    return {}
   saved=unseal(recovered.path.read_bytes())
   start=max(0,int(d.get('start',0)))
   rows=saved['original'] if d.get('original') else saved['latest']
   return dict(total=len(rows),rows=rows[start:start+100])
  if op=='state':
   def state():
    start=max(0,int(d.get('start',0)))
    owner=getattr(self,"desktop",w)
    import recovered
    return dict(archive=scope=='private' and recovered.path.exists(),instance=self.run_id,metrics=w.metrics.copy(),lifetime=w.lifetime.copy(),account=owner.account.text(),update=owner.update_status,busy=w.busy,task=w.transferring,
     message=w.msg.text() if w.transferring or w.rows else '',summary=w.summary.text() if w.transferring else '',
     retry=bool(not w.busy and w.work and w.work.pending()),rename=sorted(w.work.rename) if not w.busy and w.work else [],suggestions=w.work.suggestions() if not w.busy and w.work and w.work.rename else {},total=len(w.rows),rows=w.rows[start:start+500],batch=w.batch)
   return self.gui(state)
  if op=='retry':
   def retry():
    need(not w.busy and w.batch==d['batch'] and w.work and w.work.pending(),'任务已变化，请刷新')
    w.work.remap(d.get('changes',{}));w.execute_batch()
    self.sending=True
   with self.lock:
    self.abort.set()
    self.gui(retry)
   return {}
  if op=='clear':
   def clear():
    need(not w.busy and w.batch==d['batch'],'任务已变化，请刷新')
    w.clear_results()
   self.gui(clear);return {}
  if op=='stop':
   def stop():
    need(w.transferring and w.batch==d['batch'],'任务已结束');w.cancel()
   self.gui(stop);return {}
  if op=='dirs':
   need(not self.gui(lambda:w.busy),'电脑端忙，请稍后再试')
   return dict(names=[v['name'] for v in Cloud().ls(under(d['path'])).values() if v['is_dir']])
  if op=='abort':
   if d['ver']==self.ver:self.abort.set()
   return {}
  with self.lock:
   if op=='load':

    # A private snapshot and online validation run independently.
    share=getattr(Share,'deferred',Share)(d['url'])
    si.configure(share,scope,d.get('persist') is True)
    pin=si.preview(share) if si.pinned(share) and not (getattr(getattr(self,'share',None),'invalid',False) and self.share.sid==share.sid) else None
    stamp=None
    if pin:
     roots,total,stamp=pin
     if stamp==getattr(self,'pin_stamp',None) and not getattr(self.share,'invalid',False) and (self.complete or (self.reading and not self.abort.is_set())):
      if time.monotonic()-self.loaded_at>=120 and not self.share.checking:
       self.validate_pin(self.share,roots,d['url'])
      self.ver=token_urlsafe(12)
      return dict(ver=self.ver)
     share.cache_only=True;share.checking=True;share.expected=total
     share.cache['']=roots
    else:
     roots=share.root()
     if si.pinned(share):
      file=si.location(share,'pinned')
      try:
       stat=file.stat()
       stamp=(file,stat.st_mtime_ns,stat.st_size,[si.fields(f) for f in roots])
      except OSError:pass
      if stamp and stamp==getattr(self,'pin_stamp',None) and self.complete and not self.reading:
       with self.share.guard:share.cache.update(self.share.cache)
       self.share=share;self.roots=roots;self.ver=token_urlsafe(12)
       return dict(ver=self.ver)
    self.match_key=None;self.matches=[];self.pin_stamp=stamp
    self.abort.set();self.abort=threading.Event();self.reading=False;self.seen_hash=set();self.folders=0;self.progress=0
    self.ver=token_urlsafe(12);self.items={};self.index=[];self.by_path={};self.share=share;self.roots=roots
    self.note=share.mode;self.complete=False
    self.add((f,'/',()) for f in roots)
    if pin:
     self.note='正在读取电脑加密索引'
     self.validate_pin(share,roots,d['url'])
    if d.get('preload',True) or si.pinned(share):self.api(dict(op='scan',ver=self.ver))
    return dict(ver=self.ver)
   if op=='page':
    if getattr(getattr(self,'share',None),'invalid',False):
     raise Problem('在线验证失败或目录已变化，请再次解析以刷新')
    same=d['ver']==self.ver
    i=max(0,int(d['start'])) if same else 0
    terms=si.terms(folded(d.get('q',''))) if same else []
    excluded=si.terms(d.get('exclude','')) if same else ()
    path=d.get('path','/') if same else '/'
    t=d.get('kind',KINDS[0]) if same else KINDS[0]
    bounds=d.get('bounds') if same else None
    if bounds is not None:
     need(isinstance(bounds,list) and len(bounds)==2 and type(bounds[0]) is int and bounds[0]>=0 and (bounds[1] is None or type(bounds[1]) is int and bounds[1]>=bounds[0]),'文件大小范围无效')
    rows=[]
    browse=not bounds and not terms and t==KINDS[0] and not (excluded and path=='/')
    if not browse and self.reading and getattr(getattr(self,'share',None),'cache_only',False) and d.get('paged'):
     return dict(ver=self.ver,rows=[],cursor=0,total=0,reading=True,note=self.note,progress=self.progress)
    if same and not browse and self.complete and d.get('paged') is True:
     # Keep one result set per phone scope. Never persist search queries.
     mode=d.get('sort',0)
     need(type(mode) is int and mode in range(6),'排序方式无效')
     any_word=d.get('anyWord') is True
     signature=(self.ver,len(self.index),terms,excluded,t,bounds,any_word,mode)
     if getattr(self,'match_key',None)!=signature:
      if len(terms)==1 and not excluded and not bounds and t==KINDS[0]:
       word=terms[0]
       hits=[row for row in self.index if word in self.items[row[0]][0]['_search']]
      else:
       hits=[]
       for row in self.index:
        f=self.items[row[0]][0]
        if si.in_range(f,bounds) and si.matches(f['_search'],terms,row[4],excluded,any_word) and accepts(f,t):hits.append(row)
      if mode:
       from features import order
       hits.sort(key=lambda r:order(self.items[r[0]][0],mode),reverse=mode in (2,4))
       hits.sort(key=lambda r:not r[2])
      self.match_key=signature;self.matches=hits
     hits=self.matches
     if d.get('idsOnly') is True:
      return dict(ver=self.ver,ids=[r[0] for r in hits[i:i+1500]],total=len(hits))
     if d.get('fromScan'):i=0
     rows=hits[i:i+100]
     return dict(ver=self.ver,rows=rows,cursor=i+len(rows),total=len(hits),paged=True,reading=False,note=self.note,progress=100)
    if browse:
     from bisect import bisect_left
     positions=self.by_path.get(path,())
     pos=bisect_left(positions,i)
     for j in positions[pos:]:
      row=self.index[j]
      if not excluded or si.matches(self.items[row[0]][0]['_search'],(),path,excluded):rows.append(row)
      if len(rows)==600:
       i=j+1
       break
     else:i=len(self.index)
    while not browse and i<len(self.index) and len(rows)<600:
     row=self.index[i];i+=1
     if not accepts(self.items[row[0]][0],t):continue
     if not si.in_range(self.items[row[0]][0],bounds):continue
     if not si.matches(self.items[row[0]][0]['_search'],terms,row[4],excluded,d.get('anyWord') is True):continue
     rows.append(row)
    checking=getattr(getattr(self,'share',None),'checking',False)
    note=self.note+(' · 正在核对分享' if checking else '')
    return dict(ver=self.ver,rows=rows,cursor=i,total=len(self.index),reading=self.reading or checking,note=note,progress=self.progress)
   need(self.ver and d['ver']==self.ver,'分享已更换，请刷新')

   if op=='scan':
    if not self.reading and not self.complete:
     self.abort.clear();self.reading=True
     abort,share,roots=self.abort,self.share,self.roots
     def publish(rows,n,left,errors):
      with self.lock:
       if abort is not self.abort:return
       self.add(rows)
       if getattr(share,'cache_only',False):
        self.progress=min(99,round(len(self.index)*100/share.expected));self.note=f'正在读取加密索引 · {self.progress}%'
        return
       self.progress=round(100*(n+errors)/max(1,n+errors+left));self.note=f'{len(self.index)-self.folders} 文件 · {self.folders} 目录 · 待查 {left} · 失败 {errors}'
     def run():
      try:
       stopped,errors=self.scan(share,roots,abort.is_set,publish)
       if abort is not self.abort:return
       self.complete=not stopped and not errors
       if getattr(share,'cache_only',False):
        if errors:share.invalid=True
        if self.complete:
         self.seen_hash.clear();self.progress=100
         self.note=f'已复用电脑加密索引 · {len(self.index)-self.folders} 文件 · {self.folders} 目录'
         return
       self.note=errors[0] if errors and errors[0].startswith('请求过于频繁') else ('已暂停 · ' if stopped else '搜索完成 · ')+self.note+getattr(share,'index_note','')
      finally:
       if abort is self.abort:self.reading=False
     threading.Thread(target=run,daemon=True).start()
    return {}
   if op=='open':

    k=d['id'];f,parents=self.items[k];need(f['folder'],'请选择目录')
    if getattr(self.share,'cache_only',False):return {}
    row=next(x for x in self.index if x[0]==k)
    self.add((v,row[4].rstrip('/')+'/'+f['name'],parents+(k,)) for v in self.share.ls(k))
    return {}
   need(op in ('send','enqueue','names'),'未知操作')
   need(not getattr(self.share,'checking',False),'正在核对分享，请稍后再转存')
   need(not getattr(self.share,'invalid',False),'分享验证失败，请重新解析')
   need(not getattr(self.share,'cache_only',False) or self.complete,'请等加密索引读取完成后再转存')
   ids=set(d['ids']);need(ids and ids<=self.items.keys(),'请重新选择文件')
   choices=[f for k,(f,parents) in self.items.items() if k in ids and not ids.intersection(parents)]
   excluded=si.terms(d.get('exclude',''))
   for f in choices:
    parents=self.items[f['id']][1]
    need(not any(si.blocked(self.items[k][0]['name'],excluded) for k in parents),'选中项位于已排除目录，请重新勾选')
   from batch import name_options,apply_names
   if op=='names':return dict(options=name_options(choices))
   choices=apply_names(choices,d.get('names'))
   path=d['path'].strip()
   def begin():
    request=(choices,self.share,path,d.get('custom',''))
    if op=='enqueue':return w.enqueue(request,bool(d.get('cross')),excluded)
    need(not w.busy,'电脑端忙，请稍后再试')
    self.abort.set()
    w.begin(request,bool(d.get('cross')),excluded)
    self.sending=w.transferring
    need(self.sending,'无法开始任务')
   self.gui(begin);return {}
 def start(self):
  app=self
  sessions=Sessions(HOME.parent/'mobile-sessions.dpapi')
  html=Path(__file__).with_name('phone.html').read_bytes()
  class Handler(http.server.BaseHTTPRequestHandler):
   def log_message(self,*args):pass
   def setup(self):super().setup();self.connection.settimeout(15)
   def reply(self,data,status=200):
    payload=data if isinstance(data,bytes) else json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    self.send_response(status)
    if getattr(self,"issued",None):self.send_header("Set-Cookie",self.issued)
    self.send_header('Content-Length',str(len(payload)))
    self.send_header('Content-Type',('text/html' if isinstance(data,bytes) else 'application/json')+'; charset=utf-8')
    self.send_header('Cache-Control','no-store')
    self.send_header('Referrer-Policy','no-referrer')
    self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src data:; frame-ancestors 'none'; base-uri 'none'")
    self.end_headers()
    self.wfile.write(payload)
   def do_GET(self):
    if self.path=='/' and self.headers.get('Host')==app.host:return self.reply(html)
    self.reply({},404)
   def do_POST(self):
    if self.path=='/api':
     return self.reply({'error':'手机页面版本过旧，请刷新网页后再试，无需撤销配对'},409)
    if self.path not in ('/api/records','/api/logout','/api/recover','/api/backup'):return self.reply({'error':'请刷新手机网页'},404)
    if self.headers.get('Host')!=app.host or self.headers.get('Origin')!='https://'+app.host:
     return self.reply({'error':'访问地址不匹配，请从 Tailscale 原地址重新打开'},403)
    try:
     result,self.issued=sessions.authorize(app.key,self.headers,self.path)
    except Exception:return self.reply({'error':'电脑端暂时无法读取登录状态，请稍后重试'},503)
    if result is None:return self.reply({'error':'请使用备用码或扫码配对','pairRequired':True},401)
    if self.path!='/api/records':return self.reply(result)
    try:
     n=int(self.headers['Content-Length']);need(0<n<=4000000,'请分批选择')
     data=app.dispatch(json.loads(self.rfile.read(n)))
    except Problem as e:data=dict(error=str(e))
    except Exception:data=dict(error='操作失败，请检查分享和电脑端连接')
    self.reply(data)
  while not self.closed.is_set():
   try:
    need(TS.is_file(),'请安装 Tailscale 并登录')
    t=ts('status');state=t['BackendState']
    if state=='NoState' and not self.launched:
     self.launch_client()
    need(state=='Running',{'NoState':'正在等待 Tailscale 客户端就绪…','Stopped':'Tailscale 已断开，请打开客户端连接','NeedsLogin':'请先登录 Tailscale','Starting':'Tailscale 正在连接…'}.get(state,'请检查 Tailscale 状态'))
    need(t['Self'].get('DNSName'),'请检查 Tailscale 的 MagicDNS 设置')
    self.host=t['Self']['DNSName'].rstrip('.')+':9443'
    need('9443' not in re.findall(r'(?<!\d)9443(?!\d)',json.dumps(ts('serve','status'))),'9443 已占用，请检查 Tailscale Serve')
    self.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
    if self.server.server_port==8000:self.server.server_close();self.server=None;continue
    threading.Thread(target=self.server.serve_forever,daemon=True).start()
    local='http://127.0.0.1:'+str(self.server.server_port)
    self.proc=subprocess.Popen([TS,'serve','--https=9443',local],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    for _ in range(12):
     if self.closed.wait(.5):return
     if self.proc.poll() is not None:break
     status=json.dumps(ts('serve','status'))
     if local in status and self.host in status:
      self.url='https://'+self.host+'/'
      while not self.closed.wait(4) and self.proc.poll() is None:
       live=ts('status')
       if live['BackendState']!='Running' or live['Self']['DNSName'].rstrip('.')+':9443'!=self.host:
        self.wake.set();break
      break
    self.info='请在 Tailscale 中检查 Serve 和 HTTPS 权限'
   except Problem as e:self.info=str(e)
   except Exception:self.info='请启动并登录 Tailscale，正在重试'
   finally:
    self.url=''
    if self.proc and self.proc.poll() is None:self.proc.terminate();self.proc.wait(5)
    if self.server:self.server.shutdown();self.server.server_close()
   self.wake.wait(6);self.wake.clear()
 def launch_client(self):
  self.launched=True
  exe=TS.with_name('tailscale-ipn.exe')
  if exe.is_file() and not any((x.info['name'] or '').lower()=='tailscale-ipn.exe' for x in psutil.process_iter(['name'])):
   subprocess.Popen([str(exe)],creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 def close(self):
  if hasattr(self,"private"):self.private.close()
  self.closed.set();self.wake.set();self.abort.set()
  if self.proc and self.proc.poll() is None:self.proc.terminate()
 def dialog(self):
  d=Panel(self.w);d.setWindowTitle('手机访问');v=QVBoxLayout(d);v.setContentsMargins(24,20,24,20)
  v.addWidget(QLabel('手机连接同一 Tailscale 网络后，用相机扫码'))
  qr=QLabel();qr.setAlignment(Qt.AlignmentFlag.AlignCenter);v.addWidget(qr)
  status=QLabel();status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse);v.addWidget(status)
  v.addWidget(QLabel('长期配对 · 手机可在主题菜单生成一次性备用码。\n撤销配对会同时作废所有备用码。'))
  stay=QCheckBox('点击主窗口 × 后留在托盘，保持手机访问')
  stay.setChecked(self.w.pref('trayOnClose'))
  stay.toggled.connect(lambda yes:self.w.prefs.setValue('trayOnClose',yes));v.addWidget(stay)
  retry=QPushButton('重新连接 · 保留配对');v.addWidget(retry)
  b=QPushButton('撤销全部配对并更换二维码');v.addWidget(b)
  last=None
  def reconnect():
   self.info='正在重新检测 Tailscale…'
   try:self.launch_client()
   except OSError:self.info='无法启动客户端，请手动打开 Tailscale'
   self.wake.set();update()
  def rotate():
   if not self.url:return
   if not message(d,'撤销全部配对','所有已配对手机都将失去访问权限，需要重新扫码。仅在设备丢失或二维码泄露时使用。',True,'确认换码'):return
   if not self.url:return
   try:self.persist(True)
   except Exception:message(d,'操作失败','无法保存新密钥，原配对仍有效。');return
   update();message(d,'配对已撤销','请用手机扫描新二维码。')
  def update():
   nonlocal last
   status.setText(self.url or self.info)
   online=bool(self.url);retry.setVisible(not online);b.setEnabled(online)
   now=(self.url,self.key)
   if last==now:return
   last=now;qr.clear();qr.setVisible(online)
   if online:
    img=qrcode.make(self.url+'#'+self.key,box_size=6);buf=io.BytesIO();img.save(buf,format='PNG')
    p=QPixmap();p.loadFromData(buf.getvalue());qr.setPixmap(p)
   d.adjustSize()
  retry.clicked.connect(reconnect);b.clicked.connect(rotate);timer=QTimer(d);timer.timeout.connect(update);timer.start(1000);update();d.exec();timer.stop();d.deleteLater()
