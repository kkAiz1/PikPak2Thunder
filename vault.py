from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
import os,json,tempfile
from pathlib import Path
MAGIC=b'P2T-XL-01'
FIELDS=('username','password','device_id','root_folder_id','space')
class BackupError(Exception): pass
def validate(a):
 if not isinstance(a,dict) or set(a)!=set(FIELDS) or not all(isinstance(i,str) and len(i)<4096 for i in a.values()) or not a['username'] or not a['password']:
  raise BackupError('迅雷配置不完整')
 return a
def key(pw,salt):
 if len(pw.strip())<12:raise BackupError('请设置至少 12 位的独立备份口令')
 return Scrypt(salt=salt,length=32,n=2**17,r=8,p=1).derive(pw.encode())
def seal(a,pw):
 salt=os.urandom(16);nonce=os.urandom(12)
 return MAGIC+salt+nonce+AESGCM(key(pw,salt)).encrypt(nonce,json.dumps(validate(a),ensure_ascii=False).encode(),MAGIC)
def unseal(data,pw):
 if not data.startswith(MAGIC) or not 55<len(data)<131072:raise BackupError('请选择本工具导出的 .p2tx 文件')
 d=data[len(MAGIC):]
 try:return validate(json.loads(AESGCM(key(pw,d[:16])).decrypt(d[16:28],d[28:],MAGIC)))
 except Exception:raise BackupError('口令错误或备份损坏，未写入任何配置') from None
def write_backup(path,a,pw):
 out=Path(path)
 if out.suffix.lower()!='.p2tx':raise BackupError('文件后缀应为 .p2tx')
 data=seal(a,pw)
 if unseal(data,pw)!=a:raise BackupError('加密校验失败')
 with tempfile.NamedTemporaryFile(dir=out.parent,delete=False) as f:
  tmp=Path(f.name)
  f.write(data)
 try:os.replace(tmp,out)
 finally:tmp.unlink(missing_ok=True)
def read_backup(path,pw):
 with open(path,'rb') as f:return unseal(f.read(131072),pw)
