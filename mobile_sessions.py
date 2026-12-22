"""Per-browser sessions, persisted independently of the installation directory."""
import hashlib,hmac,time,threading,secrets,os
from http.cookies import SimpleCookie
from jobs import seal,unseal
from core import Problem
DAY=86400
LIFE=365*DAY
NAME='__Host-p2t'
def digest(value):return hashlib.sha256(value.encode()).hexdigest()
def cookie(token):
 return f'{NAME}={token}; Path=/; Max-Age={LIFE if token else 0}; Secure; HttpOnly; SameSite=Strict'

class Sessions:
 def __init__(self,path):
  self.file=path
  self.lock=threading.RLock()
  self.data=None
 def load(self,key):
  if self.data is None:
   self.data=unseal(self.file.read_bytes()) if self.file.exists() else {}
  if self.data.get('owner')!=digest(key):
   return dict(owner=digest(key),devices={},recovery={})
  return self.data
 def save(self,state):
  tmp=self.file.with_suffix('.tmp')
  try:
   tmp.write_bytes(seal(state));os.replace(tmp,self.file)
   self.data=state
  finally:tmp.unlink(missing_ok=True)
 def authorize(self,key,headers,path,now=None):
  now=int(time.time()) if now is None else now
  jar=SimpleCookie()
  try:jar.load(headers.get('Cookie',''))
  except Exception:jar.clear()
  token=jar[NAME].value if NAME in jar else ''
  proof=headers.get('Authorization','')
  paired=hmac.compare_digest(proof.encode(),('Bearer '+key).encode())
  with self.lock:
   old=self.load(key)
   devices={k:v for k,v in old['devices'].items() if v>now}
   recovery={k:v for k,v in old['recovery'].items() if v>now}
   state=dict(owner=old['owner'],devices=devices,recovery=recovery)
   sid=digest(token)
   valid=sid in devices
   if path=='/api/logout':
    devices.pop(sid,None)
    if valid:self.save(state)
    return {},cookie('')
   if path=='/api/recover':
    code=digest(proof.removeprefix('Recovery ').strip())
    if not proof.startswith('Recovery ') or code not in recovery:return None,None
    recovery.pop(code);valid=False
   elif not paired and not valid:return None,None
   response={};set_cookie=None
   if not valid:
    if len(devices)>=128:raise Problem('配对设备过多，请在电脑管理配对')
    token=secrets.token_urlsafe(32);sid=digest(token)
   if not valid or devices[sid]<=now+335*DAY:
    devices[sid]=now+LIFE;set_cookie=cookie(token)
   if path=='/api/backup':
    code=secrets.token_urlsafe(24)
    if len(recovery)>=10:raise Problem('仍有十个备用码有效，请先使用已有备用码')
    recovery[digest(code)]=now+30*DAY
    response={'code':code}
   if set_cookie or response:self.save(state)
   return response,set_cookie
