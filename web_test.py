from main import *
import mobile,traceback
from playwright.sync_api import sync_playwright
a=app();w=Main();w.mobile=m=mobile.Mobile(w,scan)
def f(i,n,d=False):return dict(id=i,name=n,folder=d,size=202417213,hash='A'*40)
class Demo:
 def __init__(self,url):self.mode='系统代理'
 def root(self):return [f('a','旅行影像',True),f('b','海岸日记.mp4'),f('c','城市漫步',True)]
 def ls(self,k):return [f('g','旅行日记.mp4')] if k=='a' else []
mobile.Share=Demo
Cloud.__init__=lambda self:None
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
m.url='https://mock.test/'
def route(r):
 req=r.request
 if req.url==m.url:return r.fulfill(content_type='text/html',body=Path('phone.html').read_text(encoding='utf8'))
 if req.headers.get('authorization')!='Bearer '+m.key:return r.fulfill(status=403,body='{}')
 try:r.fulfill(json=m.api(req.post_data_json))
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
   assert p.evaluate("fetch('/api',{method:'POST'}).then(r=>r.status)")==403
   p.goto(m.url+'#'+m.key);p.reload()
   p.wait_for_selector('text=已连接')
   p.fill('#url','https://mypikpak.com/s/demo');p.click('#parse');p.wait_for_selector('.row')
   if os.getenv('P2T_PREVIEW'):p.screenshot(path='docs/mobile.png',full_page=True)
   assert p.evaluate('document.body.scrollWidth<=innerWidth')
   p.click('#pick');p.click('#folders button');p.wait_for_selector('#location:has-text("相册")');p.click('#choose')
   p.fill('#q','旅行日记');p.wait_for_selector('.row input');p.click('.row input')
   p.click('#back');p.click('.row:nth-child(1) input');p.click('.row:nth-child(2) input')
   p.fill('#custom','我的目录')
   p.click('#send');p.wait_for_selector('#actions');p.reload();p.click('#results')
   p.wait_for_selector('text=2 项',timeout=9000)
   assert set(plans[0])=={'/迅雷/稍后看/我的目录','/迅雷/稍后看/相册'}
   p.wait_for_selector('#retry')
   p.click('#retry');p.wait_for_selector('text=新目录')
   assert len(plans)==2 and set(plans[1])=={'/迅雷/稍后看/新目录'}
   assert len(w.rows)==2 and not w.work.pending()
   p.click('#clear');p.wait_for_selector('text=暂无转存结果')
   b.close()
  print('mobile OK');success.append(1)
 except:traceback.print_exc()
 finally:m.close();w.invoke.emit(a.quit)
threading.Thread(target=test,daemon=True).start();a.exec();sys.exit(not success)
