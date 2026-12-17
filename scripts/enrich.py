"""Bounded missing-image discovery. Match exact item captions; never attach a search thumbnail blindly."""
import re,urllib.parse as u,urllib.request,concurrent.futures
from bs4 import BeautifulSoup
from datetime import datetime,timezone,timedelta
from organize import norm,name,build
from update import fetch,PC,MOBILE,ident
from crossweb import search,valid_url
TZ=timezone(timedelta(hours=8))
IMAGE_HOSTS={'i.17173cdn.com','img1.ali213.net','fs.img4399.com','patchwiki.biligame.com','game.gtimg.cn','ossweb-img.qq.com','p.qpic.cn','inews.gtimg.com','mmbiz.qpic.cn','mmbiz.qlogo.cn','img.4399.com','pic.kts.g.mi.com','i0.hdslb.com','i1.hdslb.com','i2.hdslb.com','i3.hdslb.com','newsimg.5054399.com','img.5054399.com'}
def image_url(url):
    try:
        p=u.urlsplit(url);return p.scheme=='https' and (p.hostname in IMAGE_HOSTS or (p.hostname=='wiki.biligame.com' and u.unquote(p.path).startswith('/qqspeed/Special:Filepath/'))) and not p.username and not p.password and p.port in (None,443)
    except ValueError:return False
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not image_url(newurl):return None
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def check_image(url):
    if not image_url(url):return 'unchecked'
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Range':'bytes=0-1023'})
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=7) as r:
            b=r.read(64);return 'ok' if b.startswith((b'\x89PNG',b'\xff\xd8\xff',b'GIF8')) or (b[:4]==b'RIFF' and b[8:12]==b'WEBP') else 'unverified'
    except urllib.error.HTTPError as e:return 'broken' if e.code in (404,410) else 'unverified'
    except Exception:return 'unverified'
def find_image(raw,url,item):
    soup=BeautifulSoup(raw,'html.parser'); title=soup.title.get_text(' ',strip=True) if soup.title else ''; body=soup.select_one('#articleContent,.article-content,.gb-final-mod-article,.article-body,.article_content,.article,#mw-content-text,article,main') or soup
    lead=' '.join(body.stripped_strings)[:2000]
    if PC.search(title) or not (MOBILE.search(title+' '+lead) or u.urlsplit(url).hostname=='wiki.biligame.com' or '/z/qqfcsy/' in url or u.urlsplit(url).hostname in ('speedm.qq.com','fcsy.qq.com')):return None
    wanted=norm(item)
    if len(wanted)<2:return None
    def caption(t):
        s=norm(t)
        return s in {wanted,wanted+'套装',wanted+'赛车',wanted+'皮肤',wanted+'展示',wanted+'男',wanted+'女',wanted+'套装男',wanted+'套装女','魔法套装'+wanted,'动作套装'+wanted,'双人座椅'+wanted,'a车'+wanted,'t车'+wanted,'机甲赛车'+wanted,'骑宠'+wanted,'宠物'+wanted}
    for im in body.find_all('img'):
        v=u.urljoin(url,im.get('data-src') or im.get('data-original') or im.get('data-url') or im.get('data-lazy-src') or im.get('src') or '')
        if not image_url(v):continue
        hints=[im.get('alt',''),im.get('title','')]
        par=im.find_parent('p') or im.parent
        if par:
            nxt=par.find_next_sibling(); prev=par.find_previous_sibling()
            if nxt and not nxt.find('img'):hints.append(nxt.get_text(' ',strip=True))
            if prev and not prev.find('img') and prev.name in ('h2','h3','h4'):hints.append(prev.get_text(' ',strip=True))
        if any(caption(t) for t in hints):return v
    return None
def run(data):
    build(data);now=datetime.now(TZ).isoformat(timespec='seconds');today=now[:10]; attempts=data.setdefault('imageAttempts',{}); sources=data['sources'];events={e['id']:e for e in data['events']}
    # Prefer active/upcoming items, but rotate historical backlog and retry failures after a day.
    groups=data['catalog'];missing=[g for g in groups if not g['images'] and attempts.get(g['id'],'')[:10]!=today and not re.search('多款|盘点|盤點|活动|活動|[／/＆&]',g['name'])]
    missing.sort(key=lambda g:(not any(p['end'] and p['end']>=today for p in g['periods']),attempts.get(g['id'],'')))
    def work(g):
        urls=[]
        for i in g['eventIds']:
            src=sources.get(events[i]['source'],{});url=src.get('url','')
            if valid_url(url) and url not in urls:urls.append(url)
        try:urls+=search('Bing','QQ飞车手游 '+g['name']+' 官方 外观 返场 -端游 -电脑版')[:8]
        except Exception:pass
        for url in list(dict.fromkeys(urls))[:6]:
            if not valid_url(url):continue
            try:
                v=find_image(fetch(url),url,g['name'])
                if v and check_image(v)=='ok':return g,v,url
            except Exception:continue
        return g,None,None
    added=0;batch=missing[:16]
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for g,v,url in pool.map(work,batch):
            attempts[g['id']]=now
            if not v:continue
            src='img-'+ident(url);sources[src]=dict(name='物品圖片・'+g['name'],url=url,level='原文圖片標註',date='')
            for i in g['eventIds']:
                if not events[i].get('image') or events[i].get('imageHealth')=='broken':events[i].update(image=v,imageSource=src,imageNote='精確名稱圖說匹配；歷史外觀參考',imageHealth='ok')
            added+=1
    # Check at most 24 distinct URLs per pass, rotate least recently checked.
    health=data.setdefault('imageChecks',{});urls=sorted({e['image'] for e in events.values() if e.get('image')},key=lambda v:health.get(v,{}).get('at',''))[:40]
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for v,res in zip(urls,pool.map(check_image,urls)):
            health[v]={'state':res,'at':now}
            for e in events.values():
                if e.get('image')==v:e['imageHealth']=res
    build(data)
    return {'ok':True,'count':added,'attempted':len(batch),'checked':len(urls),'missing':data['quality']['missingImages']}
