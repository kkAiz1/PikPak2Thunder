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
