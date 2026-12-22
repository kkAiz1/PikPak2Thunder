import os,tempfile
from pathlib import Path
_test_home=tempfile.TemporaryDirectory()
os.environ['LOCALAPPDATA']=_test_home.name
Path('previews').mkdir(exist_ok=True)
import tempfile,secrets
from pathlib import Path
from mobile_sessions import *
from jobs import pairing
with tempfile.TemporaryDirectory() as d:
 path=Path(d)/'test.dpapi'
 pair=Path(d)/'mobile.dpapi'
 key=pairing(pair);s=Sessions(path)
 auth={'Authorization':'Bearer '+key}
 result,c=s.authorize(key,auth,'/api/records',0)
 assert c and 'HttpOnly' in c and 'Secure' in c
 browser={'Cookie':c.split(';')[0]}
 s=Sessions(path)
 assert s.authorize(pairing(pair),browser,'/api/records',DAY)[0]=={}
 _,c=s.authorize(key,browser,'/api/records',DAY*40)
 assert c
 result,_=s.authorize(key,browser,'/api/backup',DAY*41)
 recovery={'Authorization':'Recovery '+result['code']}
 s=Sessions(path)
 _,cookie2=s.authorize(key,recovery,'/api/recover',DAY*42)
 assert cookie2 and s.authorize(key,recovery,'/api/recover',DAY*42)[0] is None
 s.authorize(key,browser,'/api/logout',DAY*42)
 assert s.authorize(key,browser,'/api/records',DAY*42)[0] is None
 other={'Cookie':cookie2.split(';')[0]}
 assert s.authorize(key,other,'/api/records',DAY*43)[0]=={}
 assert s.authorize(pairing(pair,True),other,'/api/records',DAY*43)[0] is None
 pair.write_bytes(b'invalid')
 try:pairing(pair)
 except Exception:pass
 assert pair.read_bytes()==b'invalid'
 print('session reload, renewal, recovery, replay rejection, logout, revocation, read failure OK')
