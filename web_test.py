import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
from main import *
import mobile,traceback,tempfile
from playwright.sync_api import sync_playwright
a=app();w=Main();w.mobile=m=mobile.Mobile(w,scan)
td=tempfile.TemporaryDirectory();w.open_jobs(Path(td.name)/'test.db');w.favs=Favorites(Path(td.name)/'fav.json')
def f(i,n,d=False):return dict(id=i,name=n,folder=d,size=202417213,hash='A'*40)
class Demo:
 def __init__(self,url):self.mode='系统代理';self.sid='demo';self.sub=None
 def root(self):return [f('a','旅行影像',True),f('b','海岸日记.mp4'),f('c','城市漫步',True)]
 def ls(self,k):return [f('g','旅行日记.mp4')] if k=='a' else []
mobile.Share=Demo
Cloud.__init__=lambda self:None
Cloud.thunder=lambda self:1
Cloud.api=lambda *a:{'addition':'{"username":"demo"}'}
Cloud.ls=lambda self,p:{'folder':dict(name='相册',is_dir=True)}
plans=[]
def transfer(self,plan,stop,report):
 plans.append(dict(plan))
 time.sleep(1)
 for path,files in plan.items():
  if path.endswith('我的目录'):
   self.issue(path,Rejected(path));continue
  for file in files:report(path,file,'已校验')
Cloud.transfer=transfer
w.account.setText('迅雷 · 已连接')
m.setup_isolation()
m.url='https://mock.test/'
def route(r):
 req=r.request
 if req.url==m.url:return r.fulfill(content_type='text/html',body=Path('phone.html').read_text(encoding='utf8'))
 if req.headers.get('authorization')!='Bearer '+m.key:return r.fulfill(status=403,body='{}')
 try:r.fulfill(json=m.dispatch(req.post_data_json))
 except Exception as e:r.fulfill(json={'error':str(e)})
success=[]
def test():
 try:
  for _ in range(50):
   time.sleep(.2)
   if m.url:break
  assert m.url,m.info
  with sync_playwright() as pw:
   b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server'])
   p=b.new_page(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True)
   p.set_default_timeout(7000);p.on('pageerror',lambda e:print(e));p.on('dialog',lambda d:d.accept('新目录') if d.type=='prompt' else d.accept())
   p.route("**/*",route);p.goto(m.url)
   assert p.evaluate("fetch('/api/records',{method:'POST'}).then(r=>r.status)")==403
   p.goto(m.url+'#'+m.key);p.reload()
   p.wait_for_selector('text=已连接')
   p.fill('#url','https://mypikpak.com/s/demo');p.click('#parse');p.wait_for_selector('.row')
   p.screenshot(path='previews/Tools-Web.png')
   for skin in THEMES:
    p.click('#theme');p.click('#'+skin+'Btn');p.wait_for_timeout(320)
    assert p.locator('#theme').inner_text()==THEMES[skin]
    assert p.evaluate('document.body.scrollWidth<=innerWidth')
    p.screenshot(path='previews/phone-'+skin+'.png')
   p.click('#theme');p.click('#auroraBtn')
   p.fill('#q','海岸 城市');p.wait_for_selector('text=没有匹配的项目')
   p.select_option('#matchMode','任一匹配');p.wait_for_selector('text=匹配 2 项')
   p.click('#rangeBtn');p.fill('#minSize','100');p.fill('#maxSize','200');p.click('#applyRange');p.wait_for_selector('text=匹配 1 项')
   p.click('#rangeBtn');p.click('#noLimit');p.wait_for_selector('text=匹配 2 项')
   p.click('#wordsBtn');p.fill('#wordList','城市 城市');p.check('#autoWords');p.click('#useWords');p.wait_for_selector('text=匹配 1 项')
   assert p.input_value('#exclude')=='城市'
   p.reload();p.wait_for_selector('text=匹配 3 项')
   p.click('#wordsBtn');p.uncheck('#autoWords');p.click('#emptyWords');p.click('#useWords');p.wait_for_selector('text=城市漫步')
   assert p.evaluate('document.body.scrollWidth<=innerWidth')
   p.click('#theme');p.click('#clayBtn');p.wait_for_selector('text=黏土拟物')
   p.screenshot(path='previews/Tools-Mobile-Clay.png')
   p.reload();p.wait_for_selector('.row')
   assert p.locator('#theme').inner_text()=='黏土拟物'
   p.click('#theme');p.click('#auroraBtn');p.fill('#url','https://mypikpak.com/s/demo')
   p.select_option('#sort','名称降序');p.select_option('#sort','默认顺序')
   p.click('.row:nth-child(1) input');p.click('#enqueue');p.wait_for_selector('text=已加入，打开任务队列开始')
   p.click('#queue');p.wait_for_selector('#jobsList button');p.click('#closeJobs')
   p.click('#favorites');p.click('#addfav');p.fill('#askInput','演示收藏');p.click('#askOk');p.wait_for_selector('#stars button');p.click('#donefav')
   p.select_option('#kind','视频');p.wait_for_selector('text=匹配 2 项')
   p.select_option('#kind','重复副本');p.wait_for_selector('text=匹配 1 项')
   p.select_option('#kind','全部类型');p.wait_for_selector('text=城市漫步')
   p.click('#settings summary');p.click('#pick');p.click('#folders button');p.wait_for_selector('#location:has-text("相册")');p.click('#choose')
   p.fill('#q','旅行 日记');p.fill('#exclude','旅行影像');p.wait_for_selector('text=没有匹配的项目')
   p.fill('#exclude','花絮 预告');p.wait_for_selector('text=匹配 1 项')
   p.fill('#exclude','');p.fill('#q','旅行日记');p.wait_for_selector('.row input');p.click('.row input')
   p.click('#back');p.click('.row:nth-child(1) input');p.click('.row:nth-child(2) input')
   p.fill('#custom','我的目录')
   p.click('#send');p.click('#askOk');p.wait_for_selector('#actions');p.reload();p.click('#results')
   p.wait_for_selector('text=2 项',timeout=9000)
   assert set(plans[0])=={'/迅雷/稍后看/我的目录','/迅雷/稍后看/我的目录/旅行影像'}
   p.wait_for_selector('#retry');p.screenshot(path='previews/Tools-Results.png')
   p.click('#retry');p.fill('#askInput','新目录');p.click('#askOk');p.click('#askOk');p.wait_for_selector('text=新目录')
   assert len(plans)==2 and set(plans[1])=={'/迅雷/稍后看/新目录'}
   p.wait_for_function("document.getElementById('counts').textContent.includes('成功 2')")
   assert m.private.w.lifetime['ok']==2 and w.lifetime['ok']==0
   assert len(m.private.w.rows)==2 and not m.private.w.work.pending()
   assert not w.rows and not w.jobs.listing() and not w.favs.edit() and not m.private.w.isVisible()
   assert m.private.w.jobs.listing() and p.evaluate("localStorage.phoneFavorites")
   p.select_option('#outcome','成功');p.select_option('#outcome','全部结果')
   p.click('#clear');p.click('#askOk');p.wait_for_selector('text=暂无转存结果')
   p.click('#modeLabel');p.click('#recordSync');p.click('#askOk')
   p.wait_for_selector('text=已与电脑同步');p.wait_for_selector('text=已连接')
   p.fill('#url','https://mypikpak.com/s/demo');p.click('#parse');p.wait_for_selector('.row')
   p.click('#favorites');p.click('#addfav');p.fill('#askInput','同步收藏');p.click('#askOk');p.wait_for_selector('#stars button');p.click('#donefav')
   assert list(w.favs.edit().values())==['同步收藏']
   p.click('#modeLabel');p.click('#recordSync');p.click('#askOk')
   p.wait_for_selector('text=独立记录');p.wait_for_selector('text=已连接')
   p.click('#favorites');p.wait_for_selector('text=演示收藏')
   b.close()
  print('mobile OK');success.append(1)
 except:traceback.print_exc()
 finally:m.close();w.invoke.emit(a.quit)
threading.Thread(target=test,daemon=True).start();a.exec();sys.exit(not success)
