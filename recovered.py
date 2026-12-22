"""One encrypted mobile recovery snapshot. No desktop result synchronization."""
from jobs import HOME,seal,unseal
from batch import Batch,under,OK
import uuid
path=HOME.parent/'phone-recovery.dpapi'
def restore(w):
 if not path.is_file():return
 saved=unseal(path.read_bytes())
 rows=saved['latest']
 b=Batch(None,[],'','')
 b.recovered=True;b.account=saved['account']
 b.rename=set(saved.get("rename",[]))
 w.metrics=dict.fromkeys(w.metrics,0)
 for i,(status,name,dest,size,h) in enumerate(rows):
  p=under(dest)
  f=dict(id=str(i),folder=False,name=name,size=size,hash=h)
  if name!=saved['original'][i][1]:f['original_name']=saved['original'][i][1]
  if status=='迅雷拒绝文件名':f['_bad_name']=True;b.rename.add(p+'/'+name)
  if status in OK:b.finished.append((p,f,status))
  else:b.todo.setdefault(p,[]).append(f)
  w.measure(status,size,True)
 w.rows=rows;w.work=b;w.batch=uuid.uuid4().hex
 w.summary.setText(f'已恢复 {len(rows)} 条结果')
 w.status('已恢复手机独立记录。可重试失败项。')
 w.lifetime=dict(ok=w.metrics['ok'],bytes=w.metrics['bytes'])
def save(b):
 if not getattr(b,'recovered',False):return
 saved=unseal(path.read_bytes())
 saved['rename']=sorted(b.rename)
 for p,f,status in b.changes:
  saved['latest'][int(f['id'])]=[status,f['name'],p[3:],f['size'],f['hash']]
 tmp=path.with_suffix('.writing')
 try:tmp.write_bytes(seal(saved));tmp.replace(path)
 finally:tmp.unlink(missing_ok=True)
