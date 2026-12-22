from core import *
from search_index import blocked
ROOT='/迅雷/稍后看'
OK={'已校验','已存在','重复已跳过'}

def under(value):
 value=value.strip().replace('\\','/')
 path=target(value if value.startswith('/') else '/稍后看/'+value)
 need(path==ROOT or path.startswith(ROOT+'/'),'保存位置必须位于 /稍后看 下')
 return path

def destination_path(value):
 value=value.strip().replace(chr(92),'/')
 parts=[name.strip() for name in value.split('/') if name]
 if value.startswith('/'):
  need(parts and parts[0]=='稍后看','保存位置必须位于 /稍后看 下')
  parts=parts[1:]
 need(all(name and name not in ('.','..') for name in parts),'请检查保存路径中的空名称或相对路径')
 return ROOT+''.join('/'+safe_name(name) for name in parts)

def directory_name(f,used):
 try:base=safe_name(f['name'])
 except Problem:base='未命名-'+hashlib.sha256(f['id'].encode()).hexdigest()[:10]
 name=base;i=0
 while name.casefold() in used:
  i+=1;name=safe_name(base,i)
 used.add(name.casefold())
 return name

def name_options(choices):
 options=[]
 for f in choices:
  if not f['folder'] and len(choices)>1:continue
  ext='' if f['folder'] else os.path.splitext(f['name'])[1]
  prefix='文件夹' if f['folder'] else '文件'
  options.append([f['id'],f['name'],prefix+' '+str(len(options)+1).zfill(2)+ext])
 return options

def apply_names(choices,names):
 if not names:return choices
 need(isinstance(names,dict) and set(names)=={x[0] for x in name_options(choices)},'选择已改变，请重新确认名称')
 out=[]
 for f in choices:
  if f['id'] in names:
   v=names[f['id']]
   need(isinstance(v,str),'请填写名称')
   name=safe_name(clean(v.strip()))
   ext='' if f['folder'] else os.path.splitext(f['name'])[1]
   if ext and not name.casefold().endswith(ext.casefold()):name=safe_name(name+ext)
   f=dict(f,target_name=name)
  out.append(f)
 return out

# Local, conservative vocabulary. Never send names to a third-party service.
_THEMES = re.compile('|'.join(sorted("""
旅行 旅游 自驾 露营 登山 徒步 骑行 海边 海岛 风景 自然 城市 街头 夜景 日常 生活 家庭 校园
春季 夏季 秋季 冬季 春节 圣诞 婚礼 节日 活动 现场 舞台 演出 音乐 演唱会 舞蹈 乐器 钢琴
绘画 动画 动漫 漫画 插画 美术 艺术 设计 手工 摄影 写真 照片 相册 影像 录像 录屏 视频
电影 剧集 电视剧 综艺 短片 纪录片 预告 花絮 幕后 访谈 直播 回放 剪辑 合集 系列 精选
作品 工作室 制作 素材 资源 项目 文件 课程 教程 学习 培训 笔记 资料 文档 会议 技术 科普
游戏 攻略 体育 比赛 运动 健身 汽车 数码 宠物 动物 美食 烹饪 探店 搭配 服装 时尚
高清 蓝光 原画 原版 完整版 中文 字幕 配音 音频 有声书 小说 电子书 备份 收藏 归档
""".split(),key=len,reverse=True)))
_TAG = re.compile(r'第[一二三四五六七八九十百零两0-9]{1,5}[季集期部卷章]|(?:19|20)\d{2}年?|(?i:S\d{1,2}(?:E\d{1,3})?|4K|8K|1080P|VLOG|VOL[. ]?\d{1,3})')

def folder_candidates(name,files):
 from extras import kind
 words=list(dict.fromkeys(_THEMES.findall(name)))
 if not words:
  translations={'travel':'旅行','photo':'摄影','photos':'照片','album':'相册','music':'音乐','video':'视频','videos':'视频','movie':'电影','dance':'舞蹈','live':'现场','art':'艺术','camera':'摄影','tutorial':'教程','course':'课程','game':'游戏','collection':'合集','series':'系列','studio':'工作室','sports':'运动','design':'设计','nature':'自然','city':'城市','food':'美食'}
  words=list(dict.fromkeys(translations[w] for w in re.findall('[a-z]+',name.lower()) if w in translations))
 tags=_TAG.findall(name)
 if len(words)>1:
  yield '·'.join(words[:2])
 if words:
  yield words[0]+(' '+tags[0] if tags else '')
  if tags:yield words[0]
 types={kind(f) for f in files}
 category={'视频':'视频合集','图片':'相册','音频':'音频合集','文档':'文档集'}.get(next(iter(types)) if len(types)==1 else '', '资料集')
 if tags:yield category+' '+tags[0]
 yield category
 yield '目录 '+hashlib.sha256(name.encode()).hexdigest()[:6]

class FolderNames:
 def __init__(self,batch,stop):
  self.batch=batch;self.stop=stop;self.rules={};self.reserved={}
  for path in [*batch.todo,*(p for p,_ in batch.unread),*batch.created]:
   parent=ROOT
   for part in path[len(ROOT)+1:].split('/'):
    self.reserved.setdefault(parent,set()).add(part.casefold())
    parent+='/'+part
  for path,files in batch.todo.items():
   self.reserved.setdefault(path,set()).update(f['name'].casefold() for f in files)
 def resolve(self,path):
  if not path.startswith(ROOT+'/'):return path
  dest=ROOT
  for part in path[len(ROOT)+1:].split('/'):
   key=dest+'/'+part
   dest=self.rules.get(key,key)
  return dest
 def create(self,cloud,old,existing,error):
  if not old.startswith(ROOT+'/') or error.path!=old:raise error
  parent,original=old.rsplit('/',1)
  used=self.reserved.setdefault(parent,set())
  used.update(existing)
  attempted={original.casefold()}
  for base in folder_candidates(original,self.batch.todo.get(old,())):
   if self.stop():raise Problem('已停止')
   if base.casefold() in attempted:continue
   attempted.add(base.casefold())
   name=base;n=1
   while name.casefold() in used:
    n+=1;name=f'{base} ({n})'
   new=parent+'/'+name
   if name.casefold()==original.casefold():continue
   try:cloud.api('fs/mkdir',dict(path=new))
   except Rejected:continue
   used.add(name.casefold())
   self.rules[old]=new
   b=self.batch
   def move(path):
    return new+path[len(old):] if path==old or path.startswith(old+'/') else path
   b.todo={move(p):fs for p,fs in b.todo.items()}
   b.unread=[(move(p),f) for p,f in b.unread]
   b.errors={move(p):v for p,v in b.errors.items()}
   for p in list(self.reserved):
    if move(p)!=p:self.reserved[move(p)]=self.reserved.pop(p)
   b.auto_count+=1
   if hasattr(b,'checkpoint'):b.checkpoint(True)
   return new
  raise error

def reason(e):
 return str(e)[:150] if isinstance(e,Problem) else '连接异常，请检查网络与挂载'

class Batch:
 def __init__(self,share,choices,destination,custom,excluded=()):
  self.excluded=tuple(excluded)
  self.cross=False;self.share=share;self.todo={};self.unread=[];self.errors={};self.rename=set()
  self.finished=[];self.created=set();self.auto_count=0
  custom=custom.strip()
  base=destination_path(custom) if custom else ROOT
  used=set()
  need(not custom or base!=ROOT,'请填写稍后看下的子目录名')
  for f in choices:
   need(not blocked(f["name"],self.excluded),"选中项已被排除，请重新勾选")
   override=f.get('target_name')
   if override:
    f=dict(f,original_name=f['name'],name=override)
   if f['folder']:
    if len(choices)==1 and base!=ROOT:
     path=base.rsplit('/',1)[0]+'/'+override if override else base
    else:path=base+'/'+directory_name(f,used)
    self.unread.append((path,f))
   else:
    need(custom or destination.strip(),'请填写单个文件的保存位置')
    self.todo.setdefault(base if custom else destination_path(destination),[]).append(f.copy())
 def pending(self):
  return bool(self.todo or self.unread)
 def rejected_files(self):
  return {p+'/'+f['name']:f for p,fs in self.todo.items() for f in fs if f.get('_bad_name')}
 def suggestions(self):
  files=self.rejected_files()
  out={}
  for i,path in enumerate(sorted(self.rename),1):
   ext=os.path.splitext(files[path]['name'])[1] if path in files else ''
   if len(ext.encode())>32:ext=''
   prefix='文件' if path in files else '文件夹'
   out[path]=prefix+' '+str(i).zfill(2)+ext
   if out[path]==path.rsplit('/',1)[1]:out[path]='新'+out[path]
  return out
 def remap(self,changes):
  need(isinstance(changes,dict) and changes.keys()<=self.rename,'目录已变化，请刷新')
  need(changes.keys()==self.rename,'请为被拒绝的名称填写新名称')
  files=self.rejected_files();edits={};rules={}
  for p,n in changes.items():
   need(isinstance(n,str),'请填写新名称')
   name=safe_name(clean(n.strip()))
   need(name!=p.rsplit('/',1)[-1],'请换一个不同的新名称')
   if p in files:
    ext=os.path.splitext(files[p]['name'])[1]
    if ext and not name.casefold().endswith(ext.casefold()):name=safe_name(name+ext)
    need(name!=files[p]['name'],'请换一个不同的新名称')
    edits[p]=name
   else:rules[p]=p.rsplit('/',1)[0]+'/'+name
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
  for path,name in edits.items():
   f=files[path];f.setdefault('original_name',f['name']);f['name']=name;f.pop('_bad_name',None)
  self.todo={move(p):fs for p,fs in self.todo.items()}
  self.unread=[(move(p),f) for p,f in self.unread]
  self.rename.clear()
 def run(self,stop,progress,record,cloud=Cloud):
  self.rename.clear();self.errors.clear();self.auto_count=0
  pending=self.unread;self.unread=[];seen=set()
  while pending:
   p,f=pending.pop()
   if stop():
    self.unread.extend(pending+[(p,f)]);break
   try:
    need(f['id'] not in seen,'检测到重复目录')
    seen.add(f['id'])
    children=[item for item in self.share.ls(f['id']) if not blocked(item['name'],self.excluded)]
    folders=[];used=set()
    for x in children:
     if not x['folder']:continue
     folder_name=directory_name(x,used)
     folders.append((p+'/'+folder_name,x))
    self.todo.setdefault(p,[]).extend(x.copy() for x in children if not x['folder'])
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
   if s=='迅雷拒绝文件名':
    f['_bad_name']=True;self.rename.add(p+'/'+f['name'])
   else:f.pop('_bad_name',None)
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
    c.folder_names=FolderNames(self,stop)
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
