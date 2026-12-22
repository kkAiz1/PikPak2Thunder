import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from batch import *
from unittest.mock import patch,MagicMock
def file(n):return dict(name=n,folder=False,id=n,hash='A'*40,size=100)
def folder(n):return dict(name=n,folder=True,id=n)
class ShareMock:
 fail=True
 def ls(self,k):
  if k=='root':return [folder('later'),folder('reject'),folder('network'),file('exists')]
  if k=='network' and self.fail:raise Problem('读取失败')
  if k=='reject':return [folder('child'),file('top')]
  return [file(k)]
visited=[]
class Fake(Cloud):
 def __init__(self):self.owner=lambda:True
 def _one(self,plan,stop,report):
  for p,files in plan.items():
   visited.append(p)
   if '/reject' in p:raise Rejected(ROOT+'/自定义/reject')
   self.opened(p)
   for f in files:report(p,f,'已存在' if f['name']=='exists' else '已校验')
s=ShareMock();b=Batch(s,[folder('root')],'','自定义')
def run(stop=lambda:False):
 r=[];b.run(stop,lambda n:None,lambda p,f,t:r.append((p,f['name'],t)),Fake);return r
assert len(run(lambda:True))==1 and b.pending()
r=run();assert b.rename=={ROOT+'/自定义/reject'} and len(b.finished)==2 and len(b.unread)==1,r
for name in ['../x','a/b','later','..']:
 try:b.remap({next(iter(b.rename)):name});raise AssertionError(name)
 except Problem:pass
s.fail=False;b.remap({next(iter(b.rename)):'新名字'});visited.clear()
r=run();assert not b.pending() and len(r)==3 and all(p.endswith(('新名字','新名字/child','network')) for p in visited),r
assert len(b.finished)==5
for bad in ['/其他','/稍后看/../路径','/稍后看外']:
 try:under(bad);raise AssertionError()
 except Problem:pass
b=Batch(s,[folder('A'),folder('B')],'','合集')
assert {x[0] for x in b.unread}=={ROOT+'/合集/A',ROOT+'/合集/B'}
class Partial(Fake):
 def _one(self,plan,stop,report):
  p,files=next(iter(plan.items()))
  report(p,files[0],'已校验')
  if len(files)>1:raise Problem('中断')
b=Batch(s,[file('1'),file('2')],'测试','')
for i in range(2):
 b.run(lambda:False,lambda n:None,lambda *a:None,Partial)
 assert len(b.finished)==i+1
assert not b.pending()
c=Cloud.__new__(Cloud);c.proc=MagicMock();c.port=1;c.auth='mock'
with patch('http.client.HTTPConnection') as client:
 client.return_value.getresponse.return_value.read.return_value=b'{"code":500,"message":"ErrorCode: 3 ,Error: file_rename_sensitive"}'
 try:c.api('fs/mkdir',{'path':ROOT+'/bad'});raise AssertionError()
 except Rejected as e:assert e.path.endswith('/bad')
print('isolation, remap, rejected API, interrupted, unread, nested retries OK')

# Two selected folders must stay separate, including after normalization.
items=[folder('A?'),folder('A*')]
b=Batch(s,items,'','top:test')
assert {p for p,_ in b.unread}=={ROOT+'/top_test/A_',ROOT+'/top_test/A_ (1)'}
opts=name_options(items)
choices=apply_names(items,{opts[0][0]:opts[0][2],opts[1][0]:'手动'})
b=Batch(s,choices,'','')
assert [p for p,_ in b.unread]==[ROOT+'/文件夹 01',ROOT+'/手动']
assert items[0]['name']=='A?'
one=Batch(s,apply_names(items[:1],{items[0]['id']:'单选'}),'','分类/目标')
assert one.unread[0][0]==ROOT+'/分类/单选'
class RejectFile:
 def transfer(self,plan,stop,report):
  for p,fs in plan.items():
   for f in fs:report(p,f,'迅雷拒绝文件名' if f['name']=='one.mp4' else '已校验')
files=[file('one.mp4'),file('two.mp4')]
b=Batch(s,files,'/稍后看/合集','')
b.run(lambda:False,lambda n:None,lambda *a:None,RejectFile)
assert len(b.finished)==1 and len(b.rename)==1
b.remap({next(iter(b.rename)):'改名'})
assert [f['name'] for f in b.todo[ROOT+'/合集']]==['改名.mp4'] and files[0]['name']=='one.mp4'
for invalid in ('../test','/其他/test','一/../二'):
 try:destination_path(invalid);raise AssertionError
 except Problem:pass
print('folder overrides, collisions, file retry, path confinement OK')

# Exercise the real mkdir, path remapping and checkpoint code without network I/O.
from jobs import Jobs
class DirectoryCloud(Cloud):
 def __init__(self):
  self.owner=lambda:True
  self.dirs={'/迅雷',ROOT,ROOT+'/旅行·摄影'}
  self.sent=[];self.created=[]
 def ls(self,p):
  assert p in self.dirs,p
  return {q.split('/')[-1].casefold():dict(is_dir=True) for q in self.dirs if q.rsplit('/',1)[0]==p}
 def api(self,route,body):
  if route=='fs/mkdir':
   path=body['path'];self.created.append(path)
   if '拒绝' in path or path.endswith('/舞蹈·演出'):raise Rejected(path)
   if path.endswith('/权限'):raise Problem('无创建权限')
   assert path not in self.dirs
   self.dirs.add(path)
  elif route=='fs/copy':
   self.sent.append(body['dst_dir'])
   self.misses={'0'}
  else:raise AssertionError(route)
 @contextmanager
 def source(self,items):yield '/mock'

cloud=DirectoryCloud()
b=Batch(None,[],'','')
bad=ROOT+'/旅行摄影拒绝'
b.todo={bad:[],bad+'/舞蹈演出拒绝':[file('a.mp4')],bad+'/舞蹈演出拒绝/下级':[],bad+'/拒绝1':[file('b.mp4')],bad+'/拒绝2':[file('c.mp4')],bad+'/视频合集':[],ROOT+'/正常':[],ROOT+'/权限':[]}
checkpoints=[];reports=[]
b.checkpoint=lambda *args:checkpoints.append(list(b.todo))
with patch('core.time.sleep'):
 b.run(lambda:False,lambda n:None,lambda p,f,status:reports.append((p,status)),lambda:cloud)
renamed=ROOT+'/旅行·摄影 (2)'
assert b.auto_count==4 and not b.rename,(reports,cloud.created)
assert renamed+'/舞蹈/下级' in cloud.dirs and ROOT+'/正常' in cloud.dirs
assert set(cloud.sent)=={renamed+'/舞蹈',renamed+'/视频合集 (2)',renamed+'/视频合集 (3)'},cloud.sent
assert all('拒绝' not in p for p in b.todo)
assert all('拒绝' not in p for p in checkpoints[-1])
assert ROOT+'/权限' in b.todo and cloud.created.count(ROOT+'/权限')==1
assert sum('秒传未命中' in status for _,status in reports)==3
assert len(reports)==8
print('automatic nested renames, collision isolation, failures and checkpoints OK')
