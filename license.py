import base64, hashlib, json, os, platform, uuid, time
from pub import N,E

def device_id():
    if os.name=='nt':
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Microsoft\Cryptography',0,winreg.KEY_READ|winreg.KEY_WOW64_64KEY) as k:
            raw=winreg.QueryValueEx(k,'MachineGuid')[0]
    else: raw=platform.node()+str(uuid.getnode())
    h=hashlib.sha256(('NovelWriter-v1:'+raw).encode()).hexdigest().upper()[:32]
    return '-'.join(h[i:i+8] for i in range(0,32,8))
def verify(token,device,action):
    try:
        a,b=token.strip().split('.')
        dec=lambda s:base64.urlsafe_b64decode(s+'='*(-len(s)%4))
        msg=dec(a); sig=dec(b)
        if len(sig)!=256: return None
        digest=hashlib.sha256(msg).digest()
        prefix=bytes.fromhex('3031300d060960864801650304020105000420')
        expected=b'\x00\x01'+b'\xff'*(256-len(prefix)-len(digest)-3)+b'\x00'+prefix+digest
        if int.from_bytes(sig,'big')>=N or pow(int.from_bytes(sig,'big'),E,N).to_bytes(256,'big')!=expected: return None
        p=json.loads(msg)
        if p['v']!=1 or p['device']!=device or p['action']!=action or p['exp']<time.time() or not p['nonce']: return None
        return p['nonce']
    except (ValueError,KeyError,TypeError,OverflowError): return None
