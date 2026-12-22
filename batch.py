from core import *
from search_index import blocked
ROOT='/迅雷/稍后看'
OK={'已校验','已存在','重复已跳过'}

def under(value):
 value=value.strip().replace('\\','/')
 path=target(value if value.startswith('/') else '/稍后看/'+value)
 need(path==ROOT or path.startswith(ROOT+'/'),'保存位置必须位于 /稍后看 下')
 return path

def reason(e):
 return str(e)[:150] if isinstance(e,Problem) else '连接异常，请检查网络与挂载'

class Batch:
 def __init__(self,share,choices,destination,custom,excluded=()):
  self.excluded=tuple(excluded)
  self.cross=False;self.share=share;self.todo={};self.unread=[];self.errors={};self.rename=set()
  self.finished=[];self.created=set()
  custom=custom.strip()
  base=under(custom) if custom else ROOT
  need(not custom or base!=ROOT,'请填写稍后看下的子目录名')
  for f in choices:
   need(not blocked(f["name"],self.excluded),"选中项已被排除，请重新勾选")
   if f['folder']:
    path=base if len(choices)==1 and base!=ROOT else base+'/'+safe_name(f['name'])
    self.unread.append((path,f))
   else:
    need(custom or destination.strip(),'请填写单个文件的保存位置')
    self.todo.setdefault(base if custom else under(destination),[]).append(f)
 def pending(self):
  return bool(self.todo or self.unread)
 def remap(self,changes):
  need(isinstance(changes,dict) and changes.keys()<=self.rename,'目录已变化，请刷新')
  rules={p:p.rsplit('/',1)[0]+'/'+clean(n.strip()) for p,n in changes.items() if n.strip()}
  def move(p):
   for old,new in rules.items():
    if p==old or p.startswith(old+'/'):return new+p[len(old):]
   return p
  paths=set(self.todo)|{p for p,_ in self.unread}|self.created
  for old,new in rules.items():
   need(old!=ROOT and new.startswith(ROOT+'/'),'不能更改总目录')
   if old!=new:
    need(not any(p.casefold()==new.casefold() or p.casefold().startswith(new.casefold()+'/') for p in paths if not (p==old or p.startswith(old+'/'))),'目标与本批其他目录冲突，请换一个名称')
  need(len(set(v.casefold() for v in rules.values()))==len(rules),'新目录名重复')
  self.todo={move(p):fs for p,fs in self.todo.items()}
  self.unread=[(move(p),f) for p,f in self.unread]
 def run(self,stop,progress,record,cloud=Cloud):
  self.rename.clear();self.errors.clear()
  pending=self.unread;self.unread=[];seen=set()
  while pending:
   p,f=pending.pop()
   if stop():
    self.unread.extend(pending+[(p,f)]);break
   try:
    need(f['id'] not in seen,'检测到重复目录')
    seen.add(f['id'])
    children=[item for item in self.share.ls(f['id']) if not blocked(item['name'],self.excluded)]
    folders=[]
    for x in children:
     if not x['folder']:continue
     try:folder_name=safe_name(x['name'])
     except Problem:folder_name='未命名-'+hashlib.sha256(x['id'].encode()).hexdigest()[:10]
     folders.append((p+'/'+folder_name,x))
    self.todo.setdefault(p,[]).extend(x for x in children if not x['folder'])
    pending.extend(folders)
    if hasattr(self,'checkpoint'):
     self.checkpoint(False,pending)
   except Exception as e:
    self.unread.append((p,f));self.errors[p]=reason(e)
  total=sum(len(fs) or 1 for fs in self.todo.values())+len(self.unread)
  progress(total)
  def folder(p,s):
   record(p,dict(name='📁 '+p.split('/')[-1],size=0,hash=''),s)
  for p,_ in self.unread:folder(p,self.errors.get(p,'未处理') if not stop() else '未处理')
  done=set();opened=set()
  def report(p,f,s):
   done.add(id(f))
   if s in OK:self.finished.append((p,f,s))
   record(p,f,s)
   if hasattr(self,"checkpoint"):self.checkpoint()
  def issue(p,e):
   self.errors[p]='未提交 · '+reason(e)
   if isinstance(e,Rejected) and e.path.startswith(ROOT+'/'):self.rename.add(e.path)
  failure='未处理'
  try:
   if self.todo and not stop():
    c=cloud();c.issue=issue;c.opened=opened.add
    c.cross=self.cross
    if hasattr(self,'jid') or getattr(self,'recovered',False):
     sid=c.thunder();need(sid,'请连接迅雷')
     account=json.loads(c.api('admin/storage/get?id='+str(int(sid)))['addition']).get('username')
     need(account,'无法核对迅雷账号')
     need(not getattr(self,'account','') or self.account==account,'原任务的迅雷账号不一致')
     self.account=account
     if hasattr(self,'checkpoint'):self.checkpoint(True)
    c.transfer(self.todo,stop,report)
  except Exception as e:failure=reason(e)
  good={id(f) for _,f,_ in self.finished}
  for p,fs in list(self.todo.items()):
   if p in opened:self.created.add(p)
   error=self.errors.get(p,failure)
   if not fs:
    if p in opened:
     del self.todo[p];folder(p,'目录已就绪')
    else:folder(p,error)
   else:
    for f in fs:
     if id(f) not in done:record(p,f,error)
    remaining=[f for f in fs if id(f) not in good]
    if remaining:self.todo[p]=remaining
    else:del self.todo[p]
  return total
