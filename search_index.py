import hashlib, threading, time, uuid, re
from core import HOME

import unicodedata

def fold(text):
 return unicodedata.normalize('NFKC',text).casefold()

def terms(query):
 return tuple(dict.fromkeys(re.findall(r'[^\s,，]+',fold(query))))

def blocked(name,words):
 if not words:return False
 value=fold(name)
 return any(word in value for word in words)

def in_range(f,bounds):
 if bounds is None:return True
 lo,hi=bounds
 return not f['folder'] and lo<=f['size'] and (hi is None or f['size']<=hi)

def matches(name,words,path,excluded,any_word=False):
 return ((not words or (any if any_word else all)(word in name for word in words))
         and not (excluded and (any(word in name for word in excluded) or blocked(path,excluded))))

directory=HOME.parent/'search-v1'
guard=threading.Lock()
generation={}
def clear(scope):
 with guard:
  generation[scope]=generation.get(scope,0)+1
  for p in directory.glob(scope+'-*.idx'):p.unlink(missing_ok=True)

def location(share,scope):
 key=hashlib.sha256((share.sid+'/'+(share.sub or '')).encode()).hexdigest()
 return directory/(scope+'-'+key+'.idx')

def pinned(share):
 return bool(getattr(share,'sid',None) and location(share,'pinned').is_file())

def configure(share,scope,enabled):
 if pinned(share):scope='pinned';enabled=True
 share.index_scope=scope if enabled else ''
 share.index_generation=generation.get(scope,0)
 share.index_note=''

def fields(f):
 return {k:f[k] for k in ('id','name','folder','size','hash') if k in f}

def indexed(scan,share,roots,stop,publish):
 from jobs import seal,unseal
 scope=getattr(share,'index_scope','')
 if not scope or not hasattr(share,'sid'):return scan(share,roots,stop,publish)
 def current():return generation.get(scope,0)==share.index_generation and share.index_scope==scope
 if not current() and getattr(share,'cache_only',False):return False,['索引已变化']
 if not current():return scan(share,roots,stop,publish)
 path=location(share,scope)
 signature=[fields(f) for f in roots]
 if getattr(share,'cache_only',False):
  tree={}
  def emit(chunk):
   for f,_,parents in chunk:
    if f['folder']:tree[f['id']]=[]
    if parents:tree[parents[-1]].append(f)
   publish(chunk,0,1,0)
  try:
   valid=read_index(path,signature,stop,emit)
   if stop():return True,[]
   if valid is not True or not current():raise ValueError
   with share.guard:share.cache.update(tree)
   return False,[]
  except InterruptedError:return True,[]
  except Exception:return False,['固定索引不可用，请重新解析']
 rows=None
 try:
  if not getattr(share,'rebuild',False) and (scope=='pinned' or 0<=time.time()-path.stat().st_mtime<86400):
   rows=read_index(path,signature,stop)
 except Exception:pass
 if rows is not None and current():
  share.index_note=' · 已复用电脑加密索引' if scope=='pinned' else ' · 已复用索引'
  if scope=='pinned' and hasattr(share,'guard'):
   # Restore only this share's complete directory tree, never a partial scan.
   tree={f['id']:[] for f,_,_ in rows if f['folder']}
   for item,_,parents in rows:
    if parents:tree[parents[-1]].append(item)
   with share.guard:share.cache.update(tree)
  count=sum(f['folder'] for f,_,_ in rows)
  for i in range(0,max(1,len(rows)),2000):
   if stop():return True,[]
   publish(rows[i:i+2000],count,0,0)
  return False,[]
 if getattr(share,"cache_only",False):return False,["固定索引不可用，请重新解析"]
 result=[]
 def capture(batch,*args):
  result.extend(batch)
  publish(batch,*args)
 status=scan(share,roots,stop,capture)
 if not any(status) and current() and not stop():
  tmp=path.with_suffix('.'+uuid.uuid4().hex+'.tmp')
  try:
   directory.mkdir(parents=True,exist_ok=True)
   if scope=='pinned':write_pin(tmp,signature,result,stop)
   else:tmp.write_bytes(seal([signature,[(fields(f),p,ids) for f,p,ids in result]]))
   with guard:
    if current() and not stop():
     directory.mkdir(parents=True,exist_ok=True)
     tmp.replace(path)
     share.index_note=' · 索引已保存'
     share.rebuild=False
     for old in ([] if scope=='pinned' else directory.glob(scope+'-*.idx')):
      if time.time()-old.stat().st_mtime>=86400:old.unlink(missing_ok=True)
  except Exception:share.index_note=' · 索引保存失败'
  finally:
   try:tmp.unlink(missing_ok=True)
   except OSError:pass
 return status

# Encrypt each block separately to avoid a giant temporary Unicode string.
_MAGIC=b'P2TIDX02'
def preview(share):
 from jobs import unseal
 file=location(share,'pinned')
 try:
  info=file.stat()
  with file.open('rb') as stream:
   if stream.read(len(_MAGIC))!=_MAGIC:return None
   n=int.from_bytes(stream.read(8),'little')
   if not 0<n<=67108864:return None
   roots,_,total=unseal(stream.read(n))
   if not isinstance(roots,list) or not roots or total<len(roots):return None
   return roots,total,(file,info.st_mtime_ns,info.st_size)
 except Exception:return None

def write_pin(path,signature,rows,stop=lambda:False):
 from jobs import seal
 nonce=uuid.uuid4().hex
 with path.open('wb') as stream:
  stream.write(_MAGIC)
  def block(value):
   blob=seal(value)
   stream.write(len(blob).to_bytes(8,'little'))
   stream.write(blob)
  block([signature,nonce,len(rows)])
  for i in range(0,len(rows),8192):
   if stop():raise InterruptedError
   block([nonce,i,[[ids[-1] if ids else None,f['id'],f['name'],f['folder'],f['size'],f.get('hash','')] for f,_,ids in rows[i:i+8192]]])

def read_index(path,signature,stop=lambda:False,emit=None):
 from jobs import unseal
 with path.open('rb') as stream:
  if stream.read(len(_MAGIC))!=_MAGIC:
   stream.seek(0)
   sig,rows=unseal(stream.read())
   if sig!=signature:return None
   chains={}
   for i,(f,p,ids) in enumerate(rows):
    parent,ancestors=chains.setdefault(ids[-1] if ids else None,(p,tuple(ids)))
    rows[i]=(f,parent,ancestors)
   return rows
  def block():
   n=int.from_bytes(stream.read(8),'little')
   if not 0<n<=67108864:raise ValueError
   return unseal(stream.read(n))
  sig,nonce,total=block()
  if sig!=signature:return None
  folders={None:('/',())}
  rows=[]
  count=0
  while count<total:
   if stop():raise InterruptedError
   token,index,batch=block()
   if token!=nonce or index!=count or not batch:raise ValueError
   for parent,key,name,folder,size,h in batch:
    location,ids=folders[parent]
    if folder:folders[key]=(location.rstrip('/')+'/'+name,ids+(key,))
    rows.append((dict(id=key,name=name,folder=folder,size=size,hash=h),location,ids))
   count+=len(batch)
   if emit:
    emit(rows);rows=[]
  if count!=total or stream.read(1):raise ValueError
  return True if emit else rows
