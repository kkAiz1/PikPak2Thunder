"""Opt-in still images only. Never persist signed URLs or pixels."""
import io,threading,time,re
from collections import OrderedDict
from urllib import parse,request
from PIL import Image,ImageOps
from PyQt6.QtCore import Qt,QSize,QRectF
from PyQt6.QtGui import QIcon,QPixmap,QPainter,QPainterPath
from PyQt6.QtWidgets import QStyledItemDelegate
from core import NoRedirect,RateLimit
from extras import kind

slots=threading.BoundedSemaphore(5)
def put(cache,key,value,limit):
 cache[key]=value
 cache.move_to_end(key)
 if len(cache)>limit:cache.popitem(last=False)

def remember(sh,v):
 url=v.get('thumbnail_link')
 if url:
  with sh.guard:put(sh.__dict__.setdefault('_links',OrderedDict()),v['id'],url,600)

def fetch(sh,key,refresh=False):
 url=None if refresh else sh.__dict__.get('_links',{}).get(key)
 if not url:
  with sh.guard:
   if time.monotonic()>sh.expire:sh.session()
  q=parse.urlencode(dict(share_id=sh.sid,file_id=key,pass_code_token=sh.code,thumbnail_size='SIZE_LARGE'))
  info=sh.fetch('https://api-drive.mypikpak.com/drive/v1/share/file_info?'+q).get('file_info') or {}
  if info.get('id')!=key:return b''
  url=info.get('thumbnail_link')
 if not url:return b''
 dest=parse.urlsplit(url)
 host=dest.hostname or ''
 if dest.scheme!='https' or dest.port not in (None,443) or dest.username is not None or not re.fullmatch(r'(?:[a-z0-9]+-)?thumbnail-drive\.mypikpak\.com',host):return b''
 client=request.build_opener(NoRedirect(),request.ProxyHandler({'https':sh.proxy} if sh.proxy else {}))
 req=request.Request(url,headers={'User-Agent':sh.headers['User-Agent'],'Referer':'https://mypikpak.com/'})
 with client.open(req,timeout=9) as r:
  if r.headers.get_content_type() not in ('image/jpeg','image/webp','image/png'):return b''
  data=r.read(2097153)
 if len(data)>2097152:return b''
 with Image.open(io.BytesIO(data),formats=['JPEG','WEBP','PNG']) as im:
  if im.width*im.height>8000000:return b''
  small=ImageOps.fit(im.convert('RGB'),(224,140),method=Image.Resampling.LANCZOS)
  out=io.BytesIO();small.save(out,'JPEG',quality=85)
  return out.getvalue()

def get(sh,key):
 with sh.guard:
  cache=sh.__dict__.setdefault('_covers',OrderedDict())
  if key in cache:return cache[key]
  if time.monotonic()<getattr(sh,'_cooldown',0):return b''
 data=b''
 try:
  with slots:
   try:data=fetch(sh,key)
   except request.HTTPError as e:
    if e.code in (401,403,404) and key in getattr(sh,'_links',{}):data=fetch(sh,key,True)
    elif e.code==429:sh._cooldown=time.monotonic()+60
 except RateLimit:sh._cooldown=time.monotonic()+60
 except Exception:pass
 with sh.guard:put(cache,key,data,192)
 return data

class CoverDelegate(QStyledItemDelegate):
 def __init__(self,w,view):
  super().__init__(view);self.w=w;self.view=view;self.icons=OrderedDict();self.pending=set()
 def initStyleOption(self,opt,index):
  super().initStyleOption(opt,index)
  w=self.w
  if not getattr(self,'painting',False) or not w.share or not w.pref('covers'):return
  f=index.data(Qt.ItemDataRole.UserRole) if self.view is w.src else w.hits.items[index.row()][0]
  if not f or kind(f)!='视频':return
  sh=w.share;k=f['id'];key=(getattr(sh,'dev',id(sh)),k)
  if key not in self.icons and key not in self.pending and len(self.pending)<3:
   self.pending.add(key)
   def worker():
    try:data=get(sh,k)
    except Exception:data=b''
    def done():
     self.pending.discard(key)
     if sh is w.share and w.pref('covers'):
      pic=QPixmap()
      if data and pic.loadFromData(data):
       tile=QPixmap(pic.size());tile.fill(Qt.GlobalColor.transparent)
       painter=QPainter(tile);painter.setRenderHint(QPainter.RenderHint.Antialiasing)
       path=QPainterPath();path.addRoundedRect(QRectF(tile.rect()),22,22)
       painter.setClipPath(path);painter.drawPixmap(0,0,pic);painter.end()
       put(self.icons,key,QIcon(tile),180)
      else:put(self.icons,key,None,180)
     self.view.viewport().update()
    try:w.invoke.emit(done)
    except RuntimeError:pass
   threading.Thread(target=worker,daemon=True).start()
  icon=self.icons.get(key)
  if icon:
   opt.icon=icon;opt.decorationSize=QSize(32,20) if w.pref('dense') else QSize(48,30)
 def paint(self,painter,opt,index):
  self.painting=True
  try:super().paint(painter,opt,index)
  finally:self.painting=False
