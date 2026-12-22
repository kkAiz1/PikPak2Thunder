import hashlib,json,os,re,sys,subprocess,threading,time,uuid,http.client,http.server,psutil
from pathlib import Path
import urllib.request as u,urllib.parse as p
from contextlib import contextmanager
BASE=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
OL=BASE/'OL'
HOME=Path(os.environ['LOCALAPPDATA'])/'PikPak2Thunder'/'OpenList'
EXE_HASH='23578aabc8e04770fc75b705e7ad50f7391b03f6ec7f68957fa89b7b03b3761d'
child=None
def external_home():
 marker=HOME.parent/'external-openlist.dpapi'
 if (HOME/'data/data.db').is_file() or not marker.is_file():return None
 from jobs import unseal
 root=Path(unseal(marker.read_bytes()))
 if not root.is_absolute() or root.drive.startswith(chr(92)):return None
 return root if (root/'data/data.db').is_file() else None
def installed():return (HOME/'data/data.db').is_file() or bool(external_home())
def admin_url():return 'http://127.0.0.1:'+('5244' if external_home() else '15244')+'/@manage/storages'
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
 def __init__(self,path,why='目录名含敏感词'):
  self.path=path
  super().__init__(why+'，请改名：'+path.split('/')[-1])
def need(cond,msg):
 if not cond:raise Problem(msg)
def clean(s):
 need(s and s not in ('.','..') and s==s.strip() and not re.search(r'[/\\\x00-\x1f]',s),'不支持的名称或路径：'+str(s)[:80])
 return s
def safe_name(value,number=0):
 need(isinstance(value,str),'文件名无效')
 value=re.sub(r'[\x00-\x1f\x7f-\x9f]+',' ',value)
 value=re.sub(r'[<>:"/\\|?*]+','_',value).strip().rstrip('. ').strip()
 need(value and value not in ('.','..'),'清理后名称为空')
 if re.fullmatch(r'(?i)(con|prn|aux|nul|com\d|lpt\d)',value.split('.')[0]):value='_'+value
 base,ext=os.path.splitext(value)
 if len(ext.encode())>32:base,ext=value,''
 suffix=(' ('+str(number)+')' if number else '')+ext
 base=base.encode()[:240-len(suffix.encode())].decode('utf8','ignore').rstrip('. ')
 return clean((base or '_')+suffix)

def copy_reason(error):
 text=str(error).lower()
 for code,reason in [('敏感词','迅雷拒绝文件名'),('file_name_too_long','迅雷拒绝文件名'),('invalid_file_name','迅雷拒绝文件名'),('file_rename_sensitive','迅雷拒绝文件名'),('file_name_invalid','迅雷拒绝文件名'),('space_not_enough','迅雷空间不足'),('file_already_exists','同名文件已存在'),('too many requests','请求频繁'),('permission denied','没有写入权限'),('unauthorized','授权失效'),('timeout','请求超时'),('/no-data/','秒传未命中，未下载原文件')]:
  if code in text:return reason
 return ''

def target(s):
 return '/迅雷'+''.join('/'+clean(k) for k in s.strip().replace('\\','/').split('/') if k)
class NoRedirect(u.HTTPRedirectHandler):
 def redirect_request(self,*a):raise Problem('网络请求被重定向，请检查系统代理')
DIRECT=False
class Share:
 def __init__(self,url,stop=lambda:False,*,defer=False):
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
  self.expire=0
  if not defer:self.session()
 @classmethod
 def deferred(cls,url):return cls(url,defer=True)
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
   from covers import remember
   for v in d['files']:
    if not v.get('kind'):continue
    need(v['id'] not in seen and (not x or v['parent_id']==x),'目录分页不一致，请重新解析')
    seen.add(v['id'])
    if v.get('thumbnail_link') and len(self.__dict__.get('_links',{}))<600:remember(self,v)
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
  external=external_home()
  home=external or HOME
  exe=(external or OL)/'openlist.exe'
  self.port=5244 if external else 15244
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
  if d['code']!=200 and route=='fs/copy' and copy_reason(d.get('message',''))=='迅雷拒绝文件名':raise Problem('迅雷拒绝文件名')
  if d['code']!=200 and route=='fs/mkdir':
   detail=str(d.get('message',''))
   if 'file_rename_sensitive' in detail.lower() or '敏感词' in detail:raise Rejected(body['path'])
   if copy_reason(detail)=='迅雷拒绝文件名':raise Rejected(body['path'],'目录名称无效')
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
   existing=self.ls(here)
   item=existing.get(clean(s).casefold())
   here+='/'+s
   try:
    if item and not item['is_dir']:raise Rejected(here,'路径中存在同名文件')
    if not item:self.api('fs/mkdir',dict(path=here))
   except Rejected as e:
    if not hasattr(self,'folder_names'):raise
    here=self.folder_names.create(self,here,existing,e)
  return self.ls(here)
 @contextmanager
 def source(self,items):
  mount='/GCID-'+uuid.uuid4().hex
  slots={x['name']:str(i) for i,x in enumerate(items)}
  misses=self.misses=set()
  class Handler(http.server.BaseHTTPRequestHandler):
   def log_message(self,*a):pass
   def do_GET(self):
    route=self.path.split('?')[0]
    if route.startswith('/no-data/'):
     misses.add(route.rsplit('/',1)[-1]);return self.send_error(403)
    if route=='/api/me':data={'username':'','role':0}
    elif route=='/api/public/settings':data={'allow_mounted':True}
    elif route=='/api/fs/list':data={'total':len(items),'content':items}
    elif route=='/api/fs/get':
     try:name=json.loads(self.rfile.read(min(8192,int(self.headers.get('Content-Length',0)))))['path'].rsplit('/',1)[-1]
     except Exception:name=''
     data={'raw_url':url+'/no-data/'+slots.get(name,'unknown')}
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

  resolve=self.folder_names.resolve if hasattr(self,'folder_names') else lambda path:path
  for path0,group in plan.items():
   if stop():return
   dest=resolve(path0)
   try:
    for path,e in blocked.items():
     if dest==path or dest.startswith(path+'/'):raise e
    self._one({dest:group},stop,report)
   except Exception as e:
    if isinstance(e,Rejected):blocked[e.path]=e
    if not hasattr(self,'issue'):raise
    self.issue(resolve(dest),e)
 def _one(self,plan,stop,report):
  for dest,group in plan.items():
   if stop():return
   present=self.ensure(dest)
   if hasattr(self,"folder_names"):dest=self.folder_names.resolve(dest)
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
     other['_duplicate']=f['name']
     original_report(dest,other,'重复已跳过' if status in ('已校验','已存在') else '未提交 · 对应原件未成功')
   report=checked
   for f in group:
    try:
     sig=identity(f)
     if not sig:report(dest,f,'未提交 · 无有效 GCID');continue
     if sig in first:
      copies.setdefault(id(first[sig]),[]).append(f);continue
     base=safe_name(f['name']);name=base;n=0
     while name.casefold() in names or name.casefold() in present:
      if match(present.get(name.casefold()),f):break
      n+=1;name=safe_name(base,n)
     if name!=f['name']:
      f.setdefault('original_name',f['name']);f['name']=name
    except (Problem,ValueError,TypeError,KeyError,UnicodeError):
     report(dest,f,'未提交 · 文件名或元数据无效');continue
    key=name.casefold()
    if match(present.get(key),f):report(dest,f,'已存在')
    elif getattr(self,'cross',False) and sig in self.found:
     f['_duplicate']=self.found[sig][3:];report(dest,f,'重复已跳过')
    elif sig in known:report(dest,f,'重复已跳过')
    else:first[sig]=f;todo.append(f);names.add(key)
   sent=set();resolved=set()
   def complete(f,status):
    if id(f) in resolved:return
    resolved.add(id(f));report(dest,f,status)
   def submit(mount,chunk,slots):
    if stop():return
    current=self.ls(dest)
    pending=[]
    for f in chunk:
     hit=current.get(f['name'].casefold())
     if hit:complete(f,'已存在' if match(hit,f) else '未提交 · 目标同名文件有变化，请重试')
     else:pending.append(f)
    if not pending:return
    sent.update(id(f) for f in pending)
    try:
     res=self.api('fs/copy',dict(src_dir=mount,dst_dir=dest,names=[f['name'] for f in pending])) or {}
    except Exception as e:
     for f in pending:
      try:submit(mount,[f],slots) if len(pending)>1 and isinstance(e,Problem) and not stop() else complete(f,'迅雷拒绝文件名' if str(e)=='迅雷拒绝文件名' else '提交未确认 · 请重试核对')
      except Exception:complete(f,'提交未确认 · 请重试核对')
     return
    tasks=res.get('tasks') or []
    ids={id(f):t.get('id') for f,t in zip(pending,tasks)} if len(tasks)==len(pending) else {}
    for step in range(10):
     time.sleep(2)
     try:current=self.ls(dest)
     except Exception:
      if step<9 and not stop():continue
      for f in pending:complete(f,'已提交 · 目录核验失败')
      return
     for f in pending[:]:
      if match(current.get(f['name'].casefold()),f):
       complete(f,'已校验');pending.remove(f);continue
      reason=''
      if slots[f['name']] in getattr(self,'misses',set()):reason='秒传未命中，未下载原文件'
      elif ids.get(id(f)) and step in (1,4,9):
       try:
        info=self.api('task/copy/info?tid='+p.quote(str(ids[id(f)]),safe=''),{})
        if info.get('error') and info.get('end_time'):reason=copy_reason(info['error']) or '已提交 · OpenList 任务失败'
       except Exception:pass
      if reason:complete(f,reason);pending.remove(f)
     if not pending or stop():break
    for f in pending:complete(f,'已提交 · 超时未确认')
   def run_group(group):
    if stop():return
    items=[dict(name=f['name'],size=f['size'],hashinfo=json.dumps(dict(gcid=f['hash'])),modified='2026-01-01T00:00:00Z') for f in group]
    slots={f['name']:str(i) for i,f in enumerate(group)}
    try:
     with self.source(items) as mount:
      for i in range(0,len(group),10):
       if stop():return
       chunk=group[i:i+10]
       try:submit(mount,chunk,slots)
       except Exception:
        for f in chunk:complete(f,'已提交 · 校验异常' if id(f) in sent else '未提交 · 目录读取异常')
    except Exception as e:
     left=[f for f in group if id(f) not in resolved]
     if len(left)>1 and isinstance(e,Problem) and '元数据核对失败' in str(e):
      mid=len(left)//2;run_group(left[:mid]);run_group(left[mid:])
     else:
      for f in left:complete(f,'未提交 · 元数据核对失败' if '元数据核对失败' in str(e) else '未提交 · 临时挂载异常')
   for k in range(0,len(todo),50):run_group(todo[k:k+50])

def match(i,f):
 return bool(identity(f) and i and not i.get('is_dir') and int(i['size'])==f['size'] and (i.get('hash_info') or {}).get('gcid','').upper()==f['hash'].upper())

def identity(f):
 h=str(f.get('hash') or '').upper()
 n=int(f.get('size') or 0)
 if not f.get('folder') and n>0 and re.fullmatch('[A-F0-9]{40}',h) and h!='0'*40:return h,n
