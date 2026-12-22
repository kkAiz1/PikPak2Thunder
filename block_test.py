import tempfile,os
from pathlib import Path
import search_index as si
with tempfile.TemporaryDirectory() as t:
 path=Path(t)/'encrypted'
 root=dict(id='r',name='test folder',size=0,folder=True,hash='')
 rows=[(root,'/',())]+[(dict(id=str(i),name='sample',size=i,folder=False,hash=''),'/test folder',('r',)) for i in range(20000)]
 si.write_pin(path,[root],rows)
 assert si.read_index(path,[root])==rows
 assert si.read_index(path,[]) is None
 raw=path.read_bytes()
 assert b'sample' not in raw
 path.write_bytes(raw[:-3])
 try:si.read_index(path,[root])
 except Exception:pass
 else:raise AssertionError
 print('multi-block OK')
