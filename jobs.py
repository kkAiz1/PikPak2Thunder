from core import *
from batch import Batch,ROOT,OK
import win32crypt,sqlite3,secrets,zlib
from contextlib import closing

def seal(value):
 return win32crypt.CryptProtectData(zlib.compress(json.dumps(value,ensure_ascii=False).encode()),'PikPak2Thunder',None,None,None,1)
def unseal(blob):
 return json.loads(zlib.decompress(win32crypt.CryptUnprotectData(blob,None,None,None,1)[1]))
def pairing(path,rotate=False):
 path.parent.mkdir(exist_ok=True,parents=True)
 if path.exists() and not rotate:
  value=unseal(path.read_bytes())
  need(isinstance(value,str) and re.fullmatch(r'[A-Za-z0-9_-]{43}',value),'配对文件异常，请恢复原文件')
  return value
 key=secrets.token_urlsafe(32)
 tmp=path.with_suffix('.tmp');tmp.write_bytes(seal(key));tmp.replace(path)
 return key

class LazyShare:
 def __init__(self,url,stop):
  self.url=url;self.stop=stop;self.obj=None
 def ls(self,key):
  if self.obj is None:
   import search_index as si
   sh=Share(self.url,self.stop);roots=sh.root()
   if si.pinned(sh):
    si.configure(sh,'pinned',True)
    si.indexed(lambda *args:(True,[]),sh,roots,self.stop,lambda *args:None)
   self.obj=sh
  return self.obj.ls(key)

class Jobs:
 def __init__(self,path):
  self.mem=None
  if path==':memory:':
   self.mem=sqlite3.connect(':memory:',check_same_thread=False)
   self.guard=threading.RLock()
   self.mem.execute('PRAGMA temp_store=MEMORY')
  else:path.parent.mkdir(parents=True,exist_ok=True)
  self.path=path
  self.sql('CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,title BLOB,status TEXT,data BLOB)')
  self.sql("UPDATE jobs SET status='已中断' WHERE status='执行中'")
  self.sql('PRAGMA secure_delete=ON')
 def sql(self,query,*args):
  if self.mem is not None:
   with self.guard,self.mem:return self.mem.execute(query,args).fetchall()
  with closing(sqlite3.connect(self.path)) as db,db:
   return db.execute(query,args).fetchall()
 def listing(self):
  result=[]
  for i,t,s in self.sql('SELECT id,title,status FROM jobs ORDER BY rowid'):
   try:title=unseal(t)
   except Exception:title='此用户无法解密';s='不可用'
   result.append(dict(id=i,title=title,status=s))
  return result
 def remove(self,i):
  self.sql("DELETE FROM jobs WHERE id=? AND status!='执行中'",i)
 def store(self,b,status,folders=None):
  if not hasattr(b,'jid'):return
  finished={(p,f['id']) for p,f,_ in b.finished}
  todo={p:[f for f in fs if (p,f['id']) not in finished] for p,fs in b.todo.items()}
  todo={p:fs for p,fs in todo.items() if fs or not b.todo[p]}
  value=dict(url=b.url,excluded=b.excluded,todo=todo,unread=b.unread+(folders or []),rename=list(b.rename),created=list(b.created),finished=b.finished,cross=b.cross,account=getattr(b,'account',''))
  self.sql('INSERT INTO jobs VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET status=excluded.status,data=excluded.data',b.jid,seal(b.title),status,seal(value))
 def add(self,b,choices,status='等待中'):
  sh=b.share
  b.url='https://mypikpak.com/s/'+sh.sid+('/'+sh.sub if sh.sub else '')
  b.title=choices[0]['name'][:60]+(' 等 '+str(len(choices))+' 项' if len(choices)>1 else '')
  b.jid=uuid.uuid4().hex;self.store(b,status)
 def restore(self,i,stop):
  row=self.sql('SELECT title,data FROM jobs WHERE id=?',i)
  need(row,'任务不存在')
  t,blob=row[0];data=unseal(blob)
  b=Batch(LazyShare(data['url'],stop),[],'','')
  b.jid=i;b.title=unseal(t)
  for k,v in data.items():setattr(b,k,set(v) if k in ('rename','created') else v)
  for path in [*b.todo,*(p for p,f in b.unread)]:
   need(path==ROOT or path.startswith(ROOT+'/'),'目标目录无效');target(path)
  return b
