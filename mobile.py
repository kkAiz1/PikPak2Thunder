from core import *
from batch import under
from concurrent.futures import Future
from secrets import token_urlsafe,compare_digest
from PyQt6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QApplication
from PyQt6.QtCore import Qt,QTimer
from PyQt6.QtGui import QPixmap
import qrcode,io

TS=Path(os.environ['ProgramFiles'])/'Tailscale/tailscale.exe'
def ts(*args):
 return json.loads(subprocess.check_output([TS,*args,'--json'],timeout=6,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW))

class Mobile:
 def __init__(self,w,scan):
  self.w=w;self.scan=scan
  self.key=token_urlsafe(32);self.lock=threading.Lock()
  self.ver='';self.items={};self.index=[];self.note='';self.complete=False
  self.abort=threading.Event();self.reading=False;self.sending=False
  self.server=self.proc=None;self.url='';self.info='正在连接 Tailscale…';self.closed=threading.Event()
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
   self.items[f['id']]=(f,parents)
   self.index.append([f['id'],f['name'],f['folder'],f['size'],path])
 def api(self,d):
  w=self.w;op=d['op']
  if op=='state':
   def state():
    start=max(0,int(d.get('start',0)))
    return dict(account=w.account.text(),busy=w.busy,task=w.transferring,
     message=w.msg.text() if w.transferring or w.rows else '',summary=w.summary.text() if w.transferring else '',
     retry=bool(not w.busy and w.work and w.work.pending()),rename=sorted(w.work.rename) if not w.busy and w.work else [],total=len(w.rows),rows=w.rows[start:start+500],batch=w.batch)
   return self.gui(state)
  if op=='retry':
   def retry():
    need(not w.busy and w.batch==d['batch'] and w.work and w.work.pending(),'任务已变化，请刷新')
    w.work.remap(d.get('changes',{}));w.execute_batch()
    self.sending=True
   with self.lock:
    need(not self.reading,'请先结束手机搜索')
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
    need(not self.sending and not self.reading,'请先停止搜索或等待任务结束')
    share=Share(d['url']);roots=share.root()
    self.ver=token_urlsafe(12);self.items={};self.index=[];self.share=share;self.roots=roots
    self.note=share.mode;self.complete=False
    self.add((f,'/',()) for f in roots)
    return dict(ver=self.ver)
   if op=='page':
    i=int(d['start']) if d['ver']==self.ver else 0
    return dict(ver=self.ver,rows=self.index[i:i+600],total=len(self.index),reading=self.reading,note=self.note)
   need(self.ver and d['ver']==self.ver,'分享已更换，请刷新')
   need(not self.sending,'转存中，请稍后再试')
   if op=='scan':
    if not self.reading and not self.complete:
     self.abort.clear();self.reading=True
     def publish(rows,n,left,errors):
      with self.lock:
       self.add(rows);self.note=f'已读 {n} 个目录 · 待查 {left} · 失败 {errors}'
     def run():
      try:
       stopped,errors=self.scan(self.share,self.roots,self.abort.is_set,publish)
       self.complete=not stopped and not errors
       self.note=('已暂停 · ' if stopped else '搜索完成 · ')+self.note
      finally:self.reading=False
     threading.Thread(target=run,daemon=True).start()
    return {}
   if op=='open':
    need(not self.reading,'请先停止搜索')
    k=d['id'];f,parents=self.items[k];need(f['folder'],'请选择目录')
    row=next(x for x in self.index if x[0]==k)
    self.add((v,row[4].rstrip('/')+'/'+f['name'],parents+(k,)) for v in self.share.ls(k))
    return {}
   need(op=='send' and not self.reading,'请先停止搜索，再转存')
   ids=set(d['ids']);need(ids and ids<=self.items.keys(),'请重新选择文件')
   choices=[f for k,(f,parents) in self.items.items() if k in ids and not ids.intersection(parents)]
   path=d['path'].strip()
   def begin():
    need(not w.busy,'电脑端忙，请稍后再试')
    w.begin((choices,self.share,path,d.get('custom','')))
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
  d=QDialog(self.w);d.setWindowTitle('手机访问');v=QVBoxLayout(d);v.setContentsMargins(24,20,24,20)
  v.addWidget(QLabel('手机连接同一 Tailscale 网络后，用相机扫码'))
  qr=QLabel();qr.setAlignment(Qt.AlignmentFlag.AlignCenter);v.addWidget(qr)
  status=QLabel();status.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse);v.addWidget(status)
  v.addWidget(QLabel('二维码可操作网盘，请勿分享。电脑端退出后失效。'))
  b=QPushButton('撤销全部配对并更换二维码');v.addWidget(b)
  def rotate():self.key=token_urlsafe(32);update()
  def update():
   status.setText(self.url or self.info);qr.clear()
   if self.url:
    img=qrcode.make(self.url+'#'+self.key,box_size=6);buf=io.BytesIO();img.save(buf,format='PNG')
    p=QPixmap();p.loadFromData(buf.getvalue());qr.setPixmap(p)
  b.clicked.connect(rotate);timer=QTimer(d);timer.timeout.connect(update);timer.start(2000);update();d.exec();timer.stop();d.deleteLater()
