from core import *
import zipfile,tempfile
from extras import VERSION
REPO='https://github.com/kkAiz1/PikPak2Thunder'
class Redirect(u.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  v=p.urlsplit(newurl)
  need(v.scheme=='https' and v.hostname in ('github.com','release-assets.githubusercontent.com','objects.githubusercontent.com'),'更新地址无效')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
def unpack(archive,folder,digest):
 h=hashlib.sha256()
 with archive.open('rb') as handle:
  for chunk in iter(lambda:handle.read(1048576),b''):h.update(chunk)
 need('sha256:'+h.hexdigest()==digest,'安装包 SHA-256 不匹配')
 with zipfile.ZipFile(archive) as z:
  for name in ['PikPak2Thunder.exe','OL/openlist.exe','OL/LICENSE.txt','LICENSE.txt','使用说明.txt']:
   entry=z.getinfo('PikPak2Thunder/'+name)
   need(0<entry.file_size<400000000,'文件大小无效')
   dest=folder/name;dest.parent.mkdir(parents=True,exist_ok=True)
   dest.write_bytes(z.read(entry))
def install(tag,stop,base=BASE):
 need(re.fullmatch(r'\d+\.\d+\.\d+',tag) and tuple(map(int,tag.split('.')))>tuple(map(int,VERSION.split('.'))),'版本无效')
 name='PikPak2Thunder-v'+tag+'-Windows-x64.zip'
 dst=base.parent/('PikPak2Thunder-v'+tag)
 need(not dst.exists(),'同名版本目录已存在，请先检查')
 proxy=u.getproxies_registry().get('https') or u.getproxies().get('https')
 client=u.build_opener(Redirect(),u.ProxyHandler({'https':proxy} if proxy else {}))
 with client.open('https://api.github.com/repos/kkAiz1/PikPak2Thunder/releases/latest',timeout=15) as r:data=json.loads(r.read(512000))
 need(data['tag_name']=='v'+tag and not data['draft'] and not data['prerelease'],'版本已变化，请重新检查')
 asset=next((v for v in data['assets'] if v['name']==name),None)
 need(asset and asset.get('digest') and asset['size']<500000000,'缺少可验证的便携包')
 with tempfile.TemporaryDirectory(dir=base.parent) as td:
  archive=Path(td)/'release.zip';folder=Path(td)/'app'
  with client.open(REPO+'/releases/download/v'+tag+'/'+name,timeout=40) as r, archive.open('wb') as f:
   while True:
    need(not stop(),'安装已取消')
    buf=r.read(1048576)
    if not buf:break
    f.write(buf);need(f.tell()<=asset['size'],'安装包大小异常')
  need(archive.stat().st_size==asset['size'],'下载不完整')
  unpack(archive,folder,asset['digest'])
  need(not stop(),'已取消')
  folder.rename(dst)
 return dst/'PikPak2Thunder.exe'
