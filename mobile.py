from core import *
from panels import Panel
from jobs import pairing
from batch import under
from extras import KINDS,accepts,mark
from concurrent.futures import Future
from secrets import token_urlsafe,compare_digest
from PyQt6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QApplication
from PyQt6.QtCore import Qt,QTimer
from PyQt6.QtGui import QPixmap
import qrcode,io,unicodedata
def folded(s):return unicodedata.normalize("NFKC",s).casefold().strip()

TS=Path(os.environ['ProgramFiles'])/'Tailscale/tailscale.exe'
def ts(*args):
 return json.loads(subprocess.check_output([TS,*args,'--json'],timeout=6,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW))

class Mobile:
 def __init__(self,w,scan):
  self.w=w;self.scan=scan
  self.key=token_urlsafe(32);self.lock=threading.RLock();self.seen_hash=set();self.folders=0;self.progress=0
  self.ver='';self.items={};self.index=[];self.note='';self.complete=False
  self.abort=threading.Event();self.reading=False;self.sending=False
  self.server=self.proc=None;self.url='';self.info='正在连接 Tailscale…';self.closed=threading.Event()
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
   self.index.append([f['id'],f['name'],f['folder'],f['size'],path])
 def api(self,d):
  w=self.w;op=d['op']
  if op=='queue':
   def manage():
    action=d.get('action','list');jid=d.get('id','')
    need(action in ('list','start','pause','resume','remove'),'任务操作无效')
    if action=='resume':
     need(not w.busy,'桌面忙')
     b=w.jobs.restore(jid,w.stop.is_set)
     if b.rename and 'changes' not in d:return dict(rename=sorted(b.rename))
     b.remap(d.get('changes',{}));w.work=b;w.execute_batch()
    elif action!='list':w.queue_action(action,jid)
    return dict(jobs=w.jobs.listing() if w.jobs else [],active=w.draining)
   return self.gui(manage)
  if op=='favorites':
   return dict(entries=w.favs.edit(d.get('action','list'),d.get('url',''),d.get('name','')))
  if op=='state':
   def state():
    start=max(0,int(d.get('start',0)))
    return dict(account=w.account.text(),update=w.update_status,busy=w.busy,task=w.transferring,
     message=w.msg.text() if w.transferring or w.rows else '',summary=w.summary.text() if w.transferring else '',
     retry=bool(not w.busy and w.work and w.work.pending()),rename=sorted(w.work.rename) if not w.busy and w.work else [],total=len(w.rows),rows=w.rows[start:start+500],batch=w.batch)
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

    share=Share(d['url']);roots=share.root()
    self.abort.set();self.abort=threading.Event();self.reading=False;self.seen_hash=set();self.folders=0;self.progress=0
    self.ver=token_urlsafe(12);self.items={};self.index=[];self.share=share;self.roots=roots
    self.note=share.mode;self.complete=False
    self.add((f,'/',()) for f in roots)
    if d.get('preload',True):self.api(dict(op='scan',ver=self.ver))
    return dict(ver=self.ver)
   if op=='page':
    same=d['ver']==self.ver
    i=max(0,int(d['start'])) if same else 0
    terms=folded(d.get('q','')).split() if same else []
    path=d.get('path','/') if same else '/'
    t=d.get('kind',KINDS[0]) if same else KINDS[0]
    rows=[]
    while i<len(self.index) and len(rows)<600:
     row=self.index[i];i+=1
     if not accepts(self.items[row[0]][0],t):continue
     if terms:
      name=self.items[row[0]][0]['_search']
      if not all(t in name for t in terms):continue
     elif t==KINDS[0] and row[4]!=path:continue
     rows.append(row)
    return dict(ver=self.ver,rows=rows,cursor=i,total=len(self.index),reading=self.reading,note=self.note,progress=self.progress)
   need(self.ver and d['ver']==self.ver,'分享已更换，请刷新')

   if op=='scan':
    if not self.reading and not self.complete:
     self.abort.clear();self.reading=True
     abort,share,roots=self.abort,self.share,self.roots
     def publish(rows,n,left,errors):
      with self.lock:
       if abort is not self.abort:return
       self.add(rows);self.progress=round(100*(n+errors)/max(1,n+errors+left));self.note=f'{len(self.index)-self.folders} 文件 · {self.folders} 目录 · 待查 {left} · 失败 {errors}'
     def run():
      try:
       stopped,errors=self.scan(share,roots,abort.is_set,publish)
       if abort is not self.abort:return
       self.complete=not stopped and not errors
       self.note=errors[0] if errors and errors[0].startswith('请求过于频繁') else ('已暂停 · ' if stopped else '搜索完成 · ')+self.note
      finally:
       if abort is self.abort:self.reading=False
     threading.Thread(target=run,daemon=True).start()
    return {}
   if op=='open':

    k=d['id'];f,parents=self.items[k];need(f['folder'],'请选择目录')
    row=next(x for x in self.index if x[0]==k)
    self.add((v,row[4].rstrip('/')+'/'+f['name'],parents+(k,)) for v in self.share.ls(k))
    return {}
   need(op in ('send','enqueue'),'未知操作')
   ids=set(d['ids']);need(ids and ids<=self.items.keys(),'请重新选择文件')
   choices=[f for k,(f,parents) in self.items.items() if k in ids and not ids.intersection(parents)]
   path=d['path'].strip()
   def begin():
    request=(choices,self.share,path,d.get('custom',''))
    if op=='enqueue':return w.enqueue(request,bool(d.get('cross')))
    need(not w.busy,'电脑端忙，请稍后再试')
    self.abort.set()
    w.begin(request,bool(d.get('cross')))
    self.sending=w.transferring
    need(self.sending,'无法开始任务')
   self.gui(begin);return {}
 def start(self):
  app=self
  html=Path(__file__).with_name('phone.html').read_bytes()
  class Handler(http.server.BaseHTTPRequestHandler):
   def log_message(self,*args):pass
   def setup(self):super().setup();self.connection.settimeout(15)
   def reply(self,data,status=200):
    self.send_response(status)
    self.send_header('Content-Type',('text/html' if isinstance(data,bytes) else 'application/json')+'; charset=utf-8')
    self.send_header('Cache-Control','no-store')
    self.send_header('Referrer-Policy','no-referrer')
    self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
    self.end_headers()
    self.wfile.write(data if isinstance(data,bytes) else json.dumps(data).encode())
   def do_GET(self):
    if self.path=='/' and self.headers.get('Host')==app.host:return self.reply(html)
    self.reply({},404)
   def do_POST(self):
    if self.path!='/api' or self.headers.get('Host')!=app.host or self.headers.get('Origin')!='https://'+app.host or not compare_digest(self.headers.get('Authorization','').encode(),('Bearer '+app.key).encode()):
     return self.reply({'error':'请重新扫描电脑端二维码'},403)
    try:
     n=int(self.headers['Content-Length']);need(0<n<=4000000,'请分批选择')
     data=app.api(json.loads(self.rfile.read(n)))
    except Problem as e:data=dict(error=str(e))
    except Exception:data=dict(error='操作失败，请检查分享和电脑端连接')
    self.reply(data)
  while not self.closed.is_set():
   try:
    need(TS.is_file(),'请安装 Tailscale 并登录')
    t=ts('status');need(t['BackendState']=='Running','请连接 Tailscale')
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
      while not self.closed.wait(2) and self.proc.poll() is None:pass
      break
    self.info='请在 Tailscale 中检查 Serve 和 HTTPS 权限'
   except Problem as e:self.info=str(e)
   except Exception:self.info='请启动并登录 Tailscale，正在重试'
   finally:
    self.url=''
    if self.proc and self.proc.poll() is None:self.proc.terminate();self.proc.wait(5)
    if self.server:self.server.shutdown();self.server.server_close()
   self.closed.wait(8)
 def close(self):
  self.closed.set();self.abort.set()
  if self.proc and self.proc.poll() is None:self.proc.terminate()
 def dialog(self):
  d=Panel(self.w);d.setWindowTitle('手机访问');v=QVBoxLayout(d);v.setContentsMargins(24,20,24,20)
  v.addWidget(QLabel('手机连接同一 Tailscale 网络后，用相机扫码'))
  qr=QLabel();qr.setAlignment(Qt.AlignmentFlag.AlignCenter);v.addWidget(qr)
  status=QLabel();status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse);v.addWidget(status)
  v.addWidget(QLabel('长期配对 · 请勿分享二维码。换码可撤销全部手机。'))
  b=QPushButton('撤销全部配对并更换二维码');v.addWidget(b)
  def rotate():self.persist(True);update()
  def update():
   status.setText(self.url or self.info);qr.clear()
   if self.url:
    img=qrcode.make(self.url+'#'+self.key,box_size=6);buf=io.BytesIO();img.save(buf,format='PNG')
    p=QPixmap();p.loadFromData(buf.getvalue());qr.setPixmap(p)
  b.clicked.connect(rotate);timer=QTimer(d);timer.timeout.connect(update);timer.start(2000);update();d.exec();timer.stop();d.deleteLater()
