import hashlib, threading, time, uuid, re
from jobs import seal, unseal, HOME

def terms(query):
 return [(word[1:],False) if word.startswith('-') and len(word)>1 else (word,True)
         for word in re.split(r'[\s,，]+',query) if word]

def matches(name,words):
 return all((word in name)==include for word,include in words)

directory=HOME.parent/'search-v1'
guard=threading.Lock()
generation={}
def clear(scope):
 with guard:
  generation[scope]=generation.get(scope,0)+1
  for p in directory.glob(scope+'-*.idx'):p.unlink(missing_ok=True)

def configure(share,scope,enabled):
 share.index_scope=scope if enabled else ''
 share.index_generation=generation.get(scope,0)
 share.index_note=''

def fields(f):
 return {k:f[k] for k in ('id','name','folder','size','hash') if k in f}

def indexed(scan,share,roots,stop,publish):
 scope=getattr(share,'index_scope','')
 if not scope or not hasattr(share,'sid'):return scan(share,roots,stop,publish)
 def current():return generation.get(scope,0)==share.index_generation and share.index_scope==scope
 if not current():return scan(share,roots,stop,publish)
 name=hashlib.sha256((share.sid+'/'+(share.sub or '')).encode()).hexdigest()
 path=directory/(scope+'-'+name+'.idx')
 signature=[fields(f) for f in roots]
 rows=None
 try:
  if 0<=time.time()-path.stat().st_mtime<86400:
   sig,data=unseal(path.read_bytes())
   if signature==sig:rows=[(f,p,tuple(ids)) for f,p,ids in data]
 except Exception:pass
 if rows is not None and current():
  share.index_note=' · 已复用索引'
  count=sum(f['folder'] for f,_,_ in rows)
  for i in range(0,max(1,len(rows)),2000):
   if stop():return True,[]
   publish(rows[i:i+2000],count,0,0)
  return False,[]
 result=[]
 def capture(batch,*args):
  result.extend(batch)
  publish(batch,*args)
 status=scan(share,roots,stop,capture)
 if not any(status) and current() and not stop():
  tmp=path.with_suffix('.'+uuid.uuid4().hex+'.tmp')
  try:
   data=seal([signature,[(fields(f),p,ids) for f,p,ids in result]])
   with guard:
    if current() and not stop():
     directory.mkdir(parents=True,exist_ok=True)
     tmp.write_bytes(data);tmp.replace(path)
     share.index_note=' · 索引已保存'
     for old in directory.glob(scope+'-*.idx'):
      if time.time()-old.stat().st_mtime>=86400:old.unlink(missing_ok=True)
  except Exception:share.index_note=' · 索引保存失败'
  finally:
   try:tmp.unlink(missing_ok=True)
   except OSError:pass
 return status
