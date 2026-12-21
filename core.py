import hashlib,json,os,re,sys,subprocess,threading,time,uuid,http.client,http.server,psutil
from pathlib import Path
import urllib.request as u,urllib.parse as p
from contextlib import contextmanager
BASE=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
OL=BASE/'OL'
HOME=Path(os.environ['LOCALAPPDATA'])/'PikPak2Thunder'/'OpenList'
EXE_HASH='23578aabc8e04770fc75b705e7ad50f7391b03f6ec7f68957fa89b7b03b3761d'
child=None
def installed():return (HOME/'data/data.db').is_file()
def admin_url():return 'http://127.0.0.1:15244/@manage/storages'
def shutdown():
 global child
 if child is not None and child.poll() is None:
  child.terminate()
  try:child.wait(timeout=6)
  except subprocess.TimeoutExpired:pass
 child=None
class Problem(Exception):pass
class RateLimit(Problem):pass
class Rejected(Problem):
 def __init__(self,path):
  self.path=path
  super().__init__('目录名含敏感词，请改名：'+path.split('/')[-1])
def need(cond,msg):
 if not cond:raise Problem(msg)
def clean(s):
 need(s and s not in ('.','..') and s==s.strip() and not re.search(r'[/\\\x00-\x1f]',s),'不支持的名称或路径：'+str(s)[:80])
 return s
def target(s):
 return '/迅雷'+''.join('/'+clean(k) for k in s.strip().replace('\\','/').split('/') if k)
class NoRedirect(u.HTTPRedirectHandler):
 def redirect_request(self,*a):raise Problem('网络请求被重定向，请检查系统代理')
DIRECT=False
class Share:
 def __init__(self,url,stop=lambda:False):
  m=re.search(r'https://(?:www\.)?mypikpak\.com/s/([\w-]+)(?:/([\w-]+))?',url)
  need(m,'请输入 https://mypikpak.com/s/ 开头的分享链接')
  self.sid,self.sub=m.groups()
  self.stop=stop
  self.cache={}
  self.guard=threading.RLock();self.local=threading.local();self.proxy=None
  self.code=''
  proxy=u.getproxies_registry().get('https') or u.getproxies_registry().get('http') or u.getproxies().get('https')
  if DIRECT:proxy=None
  self.proxy=proxy
  self.mode='系统代理' if proxy else '直连'
  self.opener=u.build_opener(NoRedirect(),u.ProxyHandler({'https':proxy} if proxy else {}))
  self.cid='YUMx5nI8ZU8Ap8pm'
  self.dev=uuid.uuid4().hex
  self.headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36','X-Device-Id':self.dev,'X-Client-Id':self.cid,'X-Client-Version':'2.0.0','Origin':'https://mypikpak.com','Referer':'https://mypikpak.com/'}
  self.session()
 def fetch(self,url,body=None):
  need(not self.stop(),'已停止')
  if not hasattr(self.local,'opener'):
   self.local.opener=u.build_opener(NoRedirect(),u.ProxyHandler({'https':self.proxy} if self.proxy else {}))
  req=u.Request(url,json.dumps(body).encode() if body else None,headers={**self.headers,'Content-Type':'application/json'})
  try:
   with self.local.opener.open(req,timeout=20) as r:
    need(r.headers.get_content_type()=='application/json','PikPak 未返回目录数据')
    return json.loads(r.read(12000000))
  except u.HTTPError as e:
   if e.code==429:raise RateLimit('PikPak 请求过于频繁，请稍后继续扫描')
   raise Problem('PikPak 请求失败 HTTP '+str(e.code)+'，请重新解析或检查代理')
  except OSError:raise Problem('PikPak 连接失败，请检查系统代理和网络')
 def session(self):
  ts=str(int(time.time()*1000))
  sig=self.cid+'2.0.0'+'mypikpak.com'+self.dev+ts
  for salt in SALTS:sig=hashlib.md5((sig+salt).encode()).hexdigest()
  meta=dict(timestamp=ts,captcha_sign='1.'+sig,user_id='',package_name='mypikpak.com',client_version='2.0.0')
  d=self.fetch('https://user.mypikpak.com/v1/shield/captcha/init?client_id='+self.cid,dict(client_id=self.cid,device_id=self.dev,captcha_token='',redirect_uri='xlaccsdk01://xbase.cloud/callback?state=harbor',action='GET:/drive/v1/share/detail',meta=meta))
  need(not d.get('url') and d.get('captcha_token'),'PikPak 要求额外验证，请稍后重新解析')
  self.headers['X-Captcha-Token']=d['captcha_token']
  self.expire=time.monotonic()+max(30,int(d.get('expires_in',300))-30)
 def ls(self,x=''):
  return self.pages(x,lambda rows:None,self.stop)
 def pages(self,x,emit,stop):
  with self.guard:
   lock=self.__dict__.setdefault('_locks',{}).setdefault(x,threading.Lock())
  with lock:return self._pages(x,emit,stop)
 def _pages(self,x,emit,stop):
  with self.guard:
   cached=self.cache.get(x);code=self.code
  if cached is not None:
   emit(cached);return cached
  files=[];seen=set();token=''
  while True:
   need(not stop(),'已停止')
   with self.guard:
    if time.monotonic()>self.expire:self.session()
   offset=len(files)
   q=p.urlencode(dict(share_id=self.sid,parent_id=x,pass_code_token=code,thumbnail_size='SIZE_LARGE',with_audit='true',limit=100,page_token=token))
   d=self.fetch('https://api-drive.mypikpak.com/drive/v1/share/detail?'+q)
   need(d.get('share_status')=='OK','分享不可访问：'+str(d.get('share_status_text') or d.get('share_status')))
   code=d.get('pass_code_token') or code
   for v in d['files']:
    if not v.get('kind'):continue
    need(v['id'] not in seen and (not x or v['parent_id']==x),'目录分页不一致，请重新解析')
    seen.add(v['id'])
    files.append(dict(name=v['name'],id=v['id'],folder=v['kind']=='drive#folder',size=int(v.get('size') or 0),hash=(v.get('hash') or '').upper()))
   emit(files[offset:])
   nt=d.get('next_page_token')
   if not nt:break
   need(nt!=token and d['files'],'分页失败')
   token=nt
  with self.guard:
   self.cache[x]=files
   if not x or not self.code:self.code=code
  return files
 def root(self):
  a=self.ls()
  if self.sub:
   x=self.sub
   if '_VP' in x:
    with self.opener.open('https://mypikpak.com/s/'+self.sid+'/'+x,timeout=15) as r:
     need(r.headers.get_content_type()=='text/html','目录格式错误')
     b=json.loads(re.search(rb'id="__NUXT_DATA__"[^>]*>(.*?)</script>',r.read(4000000),re.S)[1])
    z=next(i for i in b if isinstance(i,dict) and 'files' in i and 'share_status' in i)
    x=next(b[b[k]['parent_id']] for k in b[z['files']] if 'kind' in b[k])
   return self.ls(x)
  return a
SALTS=['C9qPpZLN8ucRTaTiUMWYS9cQvWOE', '+r6CQVxjzJV6LCV', 'F', 'pFJRC', '9WXYIDGrwTCz2OiVlgZa90qpECPD6olt', '/750aCr4lm/Sly/c', 'RB+DT/gZCrbV', '', 'CyLsf7hdkIRxRm215hl', '7xHvLi2tOYP0Y92b', 'ZGTXXxu8E/MIWaEDB+Sm/', '1UI3', 'E7fP5Pfijd+7K+t6Tg/NhuLq0eEUVChpJSkrKxpO', 'ihtqpG6FMt65+Xk+tWUH2', 'NhXXU9rg4XXdzo7u5o']

class Cloud:
 def __init__(self,admin=None):
  global child
  home=HOME
  exe=OL/'openlist.exe'
  self.port=15244
  need(exe.is_file(),'请完整解压便携包，保留 OL 目录')
  need(hashlib.sha256(exe.read_bytes()).hexdigest()==EXE_HASH,'内置 OpenList 校验失败，请重新解压原始便携包')
  def ready():
   for n in psutil.net_connections(kind='tcp'):
    if n.status=='LISTEN' and n.laddr.port==self.port and n.laddr.ip in ('127.0.0.1','0.0.0.0'):
     need(n.laddr.ip=='127.0.0.1' and n.pid and Path(psutil.Process(n.pid).exe()).resolve()==exe.resolve(),'本机端口被占用，请关闭其他便携版实例')
     self.pid=n.pid
     return True
   return False
  env={k:v for k,v in os.environ.items() if not k.upper().startswith('OPENLIST_')}
  cfg=home/'data/config.json'
  if not installed():
   need(admin and len(admin)>=12,'请先点击「授权迁移」导入配置或初始化 OpenList')
   cfg.parent.mkdir(parents=True,exist_ok=True)
   cfg.write_text(json.dumps(dict(scheme=dict(address='127.0.0.1',http_port=self.port,https_port=-1),log=dict(enable=False))),encoding='utf-8')
  scheme=json.loads(cfg.read_text(encoding='utf-8-sig'))['scheme']
  need(scheme['address']=='127.0.0.1' and scheme['http_port']==self.port and scheme['https_port']==-1,'OpenList 仅支持指定的本机端口')
  if not ready():
   startenv=env.copy()
   if admin and not installed():startenv['OPENLIST_ADMIN_PASSWORD']=admin
   proc=subprocess.Popen([str(exe),'server'],cwd=home,env=startenv,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   child=proc
   for _ in range(40):
    time.sleep(.5)
    if ready():break
    need(proc.poll() is None,'OpenList 启动失败，请检查目录权限')
   else:raise Problem('OpenList 启动超时')
   time.sleep(1)
  out=subprocess.run([str(exe),'admin','token'],cwd=home,env=env,capture_output=True,timeout=25,creationflags=subprocess.CREATE_NO_WINDOW)
  m=re.search(rb'Admin token:\s*(\S+)',out.stdout)
  need(m,'无法读取本机 OpenList 授权')
  self.auth=m[1].decode()
  self.owner=ready
  self.proc=psutil.Process(self.pid)
 def thunder(self):
  items=self.api('admin/storage/list?page=1&per_page=1000')['content'] or []
  for i in items:
   if i['mount_path'].rstrip('/')=='/迅雷':
    need(i['driver']=='Thunder','该路径不是普通迅雷驱动')
    return i['id']
 def backup(self,path,pw):
  from vault import FIELDS,write_backup
  sid=self.thunder()
  need(sid,'没有找到 /迅雷 挂载')
  d=self.api('admin/storage/get?id='+str(int(sid)))
  need(d['driver']=='Thunder' and d['mount_path']=='/迅雷','挂载已更改，请重试')
  fields=json.loads(d['addition'])
  write_backup(path,{k:fields.get(k) or '' for k in FIELDS},pw)
  return '已加密导出并回读校验。请将备份和口令分开保管。'
 def restore(self,fields):
  from vault import validate
  need(not self.thunder(),'已有 /迅雷 挂载，已停止导入，不覆盖当前配置')
  payload=dict(driver='Thunder',mount_path='/迅雷',addition=json.dumps(validate(fields)),disable_index=True)
  try:
   self.api('admin/storage/create',payload)
   self.ls('/迅雷')
  except Problem:
   if self.thunder():raise Problem('配置已写入，登录未确认。请打开 OpenList 查看验证提示，勿重复导入。')
   raise
  return '已导入，迅雷目录读取成功'
 def api(self,route,body=None):
  need(self.proc.is_running(),'OpenList 已退出')
  c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=45)
  try:
   c.request('GET' if body is None else 'POST','/api/'+route,json.dumps(body).encode() if body is not None else None,{'Authorization':self.auth,'Content-Type':'application/json'})
   d=json.loads(c.getresponse().read())
  finally:c.close()
  if d['code']!=200 and route=='fs/mkdir':
   detail=str(d.get('message',''))
   if 'file_rename_sensitive' in detail or '敏感词' in detail:raise Rejected(body['path'])
   for code,msg in [('space_not_enough','空间不足'),('permission denied','无创建权限'),('file_name_invalid','目录名称无效'),('file_already_exists','目录已存在')]:
    if code in detail.lower():raise Problem(msg+'：'+body['path'].split('/')[-1])
   raise Problem('创建目录失败 ('+str(d['code'])+')：'+body['path'].split('/')[-1])
  if d['code']!=200:raise Problem('OpenList '+route.split('?')[0]+' 请求失败 ('+str(d['code'])+')，请检查迅雷挂载、空间与权限')
  return d.get('data')
 def ls(self,path):
  data=self.api('fs/list',dict(path=path,refresh=True,per_page=0,page=1))
  if path=='/迅雷' or path.startswith('/迅雷/'):
   need(data.get('provider') in ('Thunder','ThunderExpert'),'请检查目标是否挂载为迅雷云盘')
  rows=data['content'] or []
  need(len(rows)==data.get('total',len(rows)),'迅雷目录读取不完整')
  return {i['name'].casefold():i for i in rows}
 def ensure(self,path):
  need(path=='/迅雷' or path.startswith('/迅雷/'),'目标路径错误')
  here='/迅雷'
  for s in path.split('/')[2:]:
   item=self.ls(here).get(clean(s).casefold())
   here+='/'+s
   if item:need(item['is_dir'],'路径中存在同名文件：'+s)
   else:self.api('fs/mkdir',dict(path=here))
  return self.ls(here)
 @contextmanager
 def source(self,items):
  mount='/GCID-'+uuid.uuid4().hex
  class Handler(http.server.BaseHTTPRequestHandler):
   def log_message(self,*a):pass
   def do_GET(self):
    route=self.path.split('?')[0]
    if route=='/api/me':data={'username':'','role':0}
    elif route=='/api/public/settings':data={'allow_mounted':True}
    elif route=='/api/fs/list':data={'total':len(items),'content':items}
    elif route=='/api/fs/get':data={'raw_url':url+'/no-data'}
    else:return self.send_error(403)
    self.send_response(200)
    self.send_header('Content-Type','application/json')
    self.end_headers()
    self.wfile.write(json.dumps(dict(code=200,data=data)).encode())
   do_POST=do_GET
  srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
  url='http://127.0.0.1:'+str(srv.server_port)
  threading.Thread(target=srv.serve_forever,daemon=True).start()
  sid=None
  try:
   sid=self.api('admin/storage/create',dict(mount_path=mount,driver='OpenList',addition=json.dumps(dict(url=url,root_folder_path='/')),disable_index=True))['id']
   src=self.ls(mount)
   need(len(src)==len(items) and all(match(src.get(f['name'].casefold()),dict(size=f['size'],hash=json.loads(f['hashinfo'])['gcid'])) for f in items),'元数据核对失败')
   yield mount
  finally:
   try:
    if sid:self.api('admin/storage/delete?id='+str(int(sid)),{})
   finally:srv.shutdown();srv.server_close()
 def transfer(self,plan,stop,report):
  need(self.owner(),'本机 OpenList 已退出')
  blocked={};self.found={}
  if getattr(self,'cross',False):
   root='/迅雷/稍后看'
   stack=[root] if '稍后看' in self.ls('/迅雷') else []
   while stack and not stop():
    here=stack.pop()
    for item in self.ls(here).values():
     if item.get('is_dir'):stack.append(here+'/'+clean(item['name']))
     else:
      sig=identity(dict(size=item.get('size'),hash=(item.get('hash_info') or {}).get('gcid')))
      if sig:self.found[sig]=here+'/'+item['name']

  for dest,group in plan.items():
   if stop():return
   try:
    for path,e in blocked.items():
     if dest==path or dest.startswith(path+'/'):raise e
    self._one({dest:group},stop,report)
   except Exception as e:
    if isinstance(e,Rejected):blocked[e.path]=e
    if not hasattr(self,'issue'):raise
    self.issue(dest,e)
 def _one(self,plan,stop,report):
  for dest,group in plan.items():
   if stop():return
   present=self.ensure(dest)
   if hasattr(self,"opened"):self.opened(dest)
   todo=[];names=set();known=set();copies={};first={}
   for item in present.values():
    if not item.get('is_dir'):
     sig=identity(dict(size=item.get('size'),hash=(item.get('hash_info') or {}).get('gcid')))
     if sig:known.add(sig)
   original_report=report
   def checked(dest,f,status):
    if getattr(self,'cross',False) and status in ('已校验','已存在') and identity(f):self.found[identity(f)]=dest+'/'+f['name']
    original_report(dest,f,status)
    for other in copies.get(id(f),[]):
     original_report(dest,other,'重复已跳过' if status in ('已校验','已存在') else '副本待确认')
   report=checked
   for f in group:
    key=clean(f['name']).casefold()
    if key in present:report(dest,f,'已存在' if match(present[key],f) else '同名冲突')
    elif key in names:report(dest,f,'同名冲突')
    elif not identity(f):report(dest,f,'无有效 GCID')
    elif getattr(self,'cross',False) and identity(f) in self.found:
     f['_duplicate']=self.found[identity(f)][3:];report(dest,f,'重复已跳过')
    elif identity(f) in known:report(dest,f,'重复已跳过')
    elif identity(f) and identity(f) in first:
     copies.setdefault(id(first[identity(f)]),[]).append(f)
    else:
     first[identity(f)]=f;todo.append(f);names.add(key)
   for k in range(0,len(todo),50):
    if stop():return
    group=todo[k:k+50]
    items=[dict(name=f['name'],size=f['size'],hashinfo=json.dumps(dict(gcid=f['hash'])),modified='2026-01-01T00:00:00Z') for f in group]
    with self.source(items) as mount:
     for i in range(0,len(group),10):
      if stop():return
      pending=group[i:i+10]
      present=self.ls(dest)
      for f in pending[:]:
       hit=present.get(f['name'].casefold())
       if hit:report(dest,f,'已存在' if match(hit,f) else '同名冲突');pending.remove(f)
      if not pending:continue
      self.api('fs/copy',dict(src_dir=mount,dst_dir=dest,names=[f['name'] for f in pending]))
      for _ in range(10):
       time.sleep(2)
       present=self.ls(dest)
       for f in pending[:]:
        if match(present.get(f['name'].casefold()),f):
         report(dest,f,'已校验');pending.remove(f)
       if not pending:break
      for f in pending:report(dest,f,'未确认秒传')
def match(i,f):
 return bool(identity(f) and i and not i.get('is_dir') and int(i['size'])==f['size'] and (i.get('hash_info') or {}).get('gcid','').upper()==f['hash'].upper())

def identity(f):
 h=str(f.get('hash') or '').upper()
 n=int(f.get('size') or 0)
 if not f.get('folder') and n>0 and re.fullmatch('[A-F0-9]{40}',h) and h!='0'*40:return h,n
