"""Extract preview frames only from explicitly reusable direct videos.
Unlicensed videos stay as source links. Frames remain candidates, not verified item photos.
"""
import json,re,subprocess,tempfile,urllib.request,urllib.parse as u
from pathlib import Path
from bs4 import BeautifulSoup
from update import ident
ROOT=Path(__file__).resolve().parents[1]
HOSTS={'game.gtimg.cn','ossweb-img.qq.com','i.17173cdn.com','pic.kts.g.mi.com','patchwiki.biligame.com'}
def allowed(v):
    try:
        p=u.urlsplit(v);return p.scheme=='https' and p.hostname in HOSTS and not p.username and not p.password and p.port in (None,443) and p.path.lower().endswith(('.mp4','.webm','.mov'))
    except ValueError:return False

def reusable(license):
    return isinstance(license,str) and bool(re.fullmatch(r'https://creativecommons\.org/(?:licenses/(?:by|by-sa|by-nc|by-nc-sa)/[\d.]+|publicdomain/zero/1\.0)/?',license))

def discover(raw,title_matches):
    soup=BeautifulSoup(raw,'html.parser')
    def walk(o):
        if isinstance(o,list):
            for x in o:yield from walk(x)
        elif isinstance(o,dict):
            if o.get('@type')=='VideoObject':yield o
            for x in o.values():
                if isinstance(x,(list,dict)):yield from walk(x)
    for s in soup.select('script[type="application/ld+json"]'):
        try:obj=json.loads(s.string or s.get_text())
        except (ValueError,TypeError):continue
        for v in walk(obj):
            url=v.get('contentUrl','');lic=v.get('license','')
            if isinstance(url,str) and allowed(url) and reusable(lic) and title_matches(v.get('name','')):return {'direct':url,'license':lic}
    return {}

class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not allowed(newurl):raise ValueError('disallowed redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def extract(src,target,seconds=2):
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-ss',str(seconds),'-i',str(src),'-frames:v','1','-vf','scale=640:-2:force_original_aspect_ratio=decrease',str(target)],check=True,timeout=25)
    if not target.is_file() or target.stat().st_size<64:raise ValueError('no frame')

def run(data):
    done=0;failed=0;out=ROOT/'site/media/frames';out.mkdir(parents=True,exist_ok=True)
    for item in data.get('itemDex',[]):
        for v in item.get('videos',[]):
            if done+failed>=6:return {'ok':True,'count':done,'failed':failed}
            url=v.get('direct','');lic=v.get('license','')
            if v.get('frames') or not allowed(url) or not reusable(lic):continue
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'SpeedRadar public catalogue preview'})
                with urllib.request.build_opener(SafeRedirect()).open(req,timeout=12) as r:
                    b=r.read(20_000_001)
                    if len(b)>20_000_000:raise ValueError('video too large')
                with tempfile.TemporaryDirectory() as tmp:
                    p=Path(tmp)/'video';p.write_bytes(b);frame=out/(ident(url)+'.webp');extract(p,frame)
                v['frames']=[{'url':'media/frames/'+frame.name,'seconds':2,'kind':'影片截圖候選（未人工核對）','license':lic}];done+=1
            except Exception:failed+=1
    return {'ok':True,'count':done,'failed':failed}
