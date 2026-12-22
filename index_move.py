"""Password-protected transfer of one complete search index."""
from pathlib import Path
import os,json,re,zlib,uuid
from vault import key,AESGCM
from jobs import seal,unseal
from core import need,Problem
import search_index as si

MAGIC=b'P2T-MOVE-01'
MAX=64*1024*1024
def packet(f):
 n=int.from_bytes(f.read(8),'little')
 need(0<n<=MAX,'备份分块长度异常')
 v=f.read(n)
 need(len(v)==n,'文件不完整')
 return v
def put(f,v):
 need(len(v)<=MAX,'索引分块过大')
 f.write(len(v).to_bytes(8,'little'));f.write(v)
def local_blocks(f):
 if f.read(8)==si._MAGIC:
  sig,nonce,count=unseal(packet(f))
  yield sig,count
  i=0
  while i<count:
   tag,pos,rows=unseal(packet(f))
   need(tag==nonce and pos==i and rows,'索引损坏')
   yield rows
   i+=len(rows)
  need(i==count and not f.read(1),'索引不完整')
 else:
  f.seek(0)
  sig,rows=unseal(f.read())
  yield sig,len(rows)
  for i in range(0,len(rows),8192):
   yield [[ids[-1] if ids else None,v['id'],v['name'],v['folder'],v['size'],v.get('hash','')] for v,_,ids in rows[i:i+8192]]
def export_index(source,out,pw,stop):
 match=re.fullmatch(r'(?:pinned|desktop)-([0-9a-f]{64})\.idx',source.name)
 need(match and out.suffix.lower()=='.p2ti','请选择有效索引和 .p2ti 文件')
 salt=os.urandom(16);cipher=AESGCM(key(pw,salt))
 tmp=out.with_name(uuid.uuid4().hex+'.tmp')
 try:
  with source.open('rb') as f,tmp.open('xb') as dest:
   dest.write(MAGIC+salt)
   for seq,value in enumerate(local_blocks(f)):
    need(not stop(),'已取消导出')
    if not seq:
     sig,count=value
     value=[match[1],sig,count]
    data=zlib.compress(json.dumps(value,ensure_ascii=False,separators=(',',':')).encode(),3)
    put(dest,cipher.encrypt(seq.to_bytes(12,'big'),data,MAGIC))
  need(not stop(),'已取消导出')
  os.replace(tmp,out)
  return count
 finally:tmp.unlink(missing_ok=True)
def import_index(source,pw,stop,approve=False):
 from cryptography.exceptions import InvalidTag
 tmp=si.directory/(uuid.uuid4().hex+'.tmp')
 try:
  with source.open('rb') as f:
   need(f.read(len(MAGIC))==MAGIC,'请选择本程序导出的 .p2ti 文件')
   cipher=AESGCM(key(pw,f.read(16)))
   def read(seq):
    raw=cipher.decrypt(seq.to_bytes(12,'big'),packet(f),MAGIC)
    decoder=zlib.decompressobj()
    data=decoder.decompress(raw,MAX)
    need(decoder.eof and not decoder.unused_data,'备份数据异常')
    return json.loads(data)
   digest,sig,count=read(0)
   need(re.fullmatch('[0-9a-f]{64}',digest) and type(count)==int and count>=0 and isinstance(sig,list),'无效索引')
   target=si.directory/('pinned-'+digest+'.idx')
   if target.exists() and not approve:return None
   si.directory.mkdir(exist_ok=True,parents=True)
   nonce=uuid.uuid4().hex;folders={None};total=0;seq=1;roots=[]
   with tmp.open('xb') as out:
    out.write(si._MAGIC);put(out,seal([sig,nonce,count]))
    while total<count:
     need(not stop(),'已取消导入')
     rows=read(seq);seq+=1
     need(0<len(rows)<=8192,'索引分块异常')
     for parent,k,name,folder,size,h in rows:
      if not (parent in folders and isinstance(k,str) and k and isinstance(name,str) and type(folder)==bool and type(size)==int and size>=0 and isinstance(h,str)):raise ValueError
      if folder:
       if k in folders:raise ValueError
       folders.add(k)
      if parent is None:roots.append(dict(id=k,name=name,folder=folder,size=size,hash=h))
     put(out,seal([nonce,total,rows]));total+=len(rows)
    need(total==count and not f.read(1) and roots==sig,'索引校验失败，保留原有缓存')
  with si.guard:
   need(not stop(),'已取消导入')
   if target.exists() and not approve:return None
   tmp.replace(target)
   si.generation['pinned']=si.generation.get('pinned',0)+1
  return total
 except InvalidTag:raise Problem('口令错误或备份损坏，未修改原索引') from None
 except (TypeError,ValueError,zlib.error):raise Problem('备份内容无效，未修改原索引') from None
 finally:tmp.unlink(missing_ok=True)
