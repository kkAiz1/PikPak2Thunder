from core import *
VERSION='1.0.3'
RELEASE='https://github.com/kkAiz1/PikPak2Thunder/releases/latest'
TYPES={'视频':'mp4 mkv avi mov ts m2ts webm wmv flv rmvb m4v mpg mpeg 3gp vob mts asf rm','图片':'jpg jpeg png gif bmp webp heic heif tif tiff avif svg raw','音频':'mp3 wav aac m4a ogg flac ape opus wma','文档':'pdf txt md doc docx xls xlsx ppt pptx epub mobi csv rtf','压缩包':'zip rar 7z gz bz2 tar xz tgz iso','字幕':'srt ass ssa vtt sub idx'}
EXT={suffix:kind for kind,extensions in TYPES.items() for suffix in extensions.split()}
KINDS=['全部类型','文件夹',*TYPES,'其他','重复副本']
def kind(f):
 return '文件夹' if f['folder'] else EXT.get(Path(f['name']).suffix[1:].casefold(),'其他')
def mark(f,seen):
 sig=identity(f)
 if sig:
  f['_copy']=sig in seen
  seen.add(sig)
def accepts(f,t):
 return not t or t==KINDS[0] or (bool(f.get('_copy')) if t=='重复副本' else kind(f)==t)
def latest():
 proxy=u.getproxies_registry().get('https') or u.getproxies().get('https')
 client=u.build_opener(NoRedirect(),u.ProxyHandler({'https':proxy} if proxy else {}))
 req=u.Request('https://api.github.com/repos/kkAiz1/PikPak2Thunder/releases/latest',headers={'User-Agent':'PikPak2Thunder/'+VERSION})
 with client.open(req,timeout=9) as resp:
  data=json.loads(resp.read(512000))
 tag=data['tag_name'].lstrip('v')
 need(re.fullmatch(r'\d+\.\d+\.\d+',tag) and not data.get('draft') and not data.get('prerelease'),'版本信息无效')
 return tag if tuple(map(int,tag.split('.')))>tuple(map(int,VERSION.split('.'))) else ''
class Favorites:
 def __init__(self,path=None):
  self.path=path or HOME.parent/'favorites.json'
  self.lock=threading.Lock()
 def edit(self,op='list',url='',name=''):
  with self.lock:
   try:
    data=json.loads(self.path.read_text(encoding='utf8')) if self.path.exists() else {}
    need(isinstance(data,dict),'收藏文件格式有误')
    if op=='list':return data
    if op=='order':
     need(isinstance(url,list) and len(url)==len(data) and set(url)==set(data),'收藏已发生变化，请刷新')
     data={k:data[k] for k in url}
    elif op=='delete':data.pop(url,None)
    elif op=='save':
     m=re.search(r'https://(?:www\.)?mypikpak\.com/s/[\w-]+(?:/[\w-]+)?',url)
     need(m and 0<len(name.strip())<=60,'请填写有效分享链接和 1 至 60 字的名称')
     data[m[0]]=name.strip()
    else:raise Problem('无效操作')
    self.path.parent.mkdir(parents=True,exist_ok=True)
    temp=self.path.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
    temp.replace(self.path)
    return data
   except (OSError,ValueError):raise Problem('无法读写本机收藏，请检查文件权限')
