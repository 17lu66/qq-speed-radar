"""Public-source reader. Never promotes search results to dated activities."""
import json, re, hashlib, sys, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timedelta, timezone, date
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'site/data.json'
TZ=timezone(timedelta(hours=8))
ARCHIVE='https://www.eryou-wiki.com/qqfc/news.html'
PC=re.compile(r'端[游遊]|电脑[版端]|電腦[版端]|PC\s*[版端]|极[速速][领領]域|極速領域|台服|国际服|國際服|角色经验卡|角色經驗卡',re.I)
MOBILE=re.compile(r'QQ\s*飞车\s*手[游遊]|QQ\s*飛車\s*手[游遊]',re.I)
RANGE=re.compile(r'(?:(20\d{2})\s*年\s*)?(\d{1,2})\s*月\s*(\d{1,2})\s*[日号]?\s*(?:[-–—~～至到])\s*(?:(20\d{2})\s*年\s*)?(\d{1,2})\s*月\s*(\d{1,2})\s*[日号]?')
HEADER=re.compile(r'^(?:#\d+\s+)?(20\d\d-\d\d-\d\d)(?:\s*(?:[~～–—]\s*(20\d\d-\d\d-\d\d)|起))?$')
MODES={'星愿宝盒':'星願寶盒','星月转盘':'星月轉盤','魔法衣橱':'魔法衣櫥','机甲珍宝':'機甲珍寶','皮肤召唤':'皮膚召喚','摘星阁':'摘星閣','骑宠幻境':'騎寵幻境','宠物秘境':'寵物秘境','赛车工坊':'工坊','工坊':'工坊','许愿池':'許願池','新补给':'新補給','礼包':'禮包','幻生':'幻生','星梦祈愿':'星夢祈願'}
def stamp(): return datetime.now(TZ).isoformat(timespec='seconds')
def ident(s): return hashlib.sha256(s.encode()).hexdigest()[:18]
def hostname(url): return (urllib.parse.urlparse(url).hostname or '').lower()
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; SpeedRadar/2.0; public information reader)','Accept-Language':'zh-CN,zh;q=0.9'})
    with urllib.request.urlopen(req,timeout=18) as r:
        raw=r.read(5_000_001)
        if len(raw)>5_000_000: raise ValueError('response too large')
        return raw

def allowed(url,label):
    h=hostname(url); p=urllib.parse.urlparse(url).path
    if PC.search(label): return False
    if h in ('speedm.qq.com','fcsy.qq.com'): return True
    if h=='pd.qq.com': return p.startswith('/g/qqspeedm/') and bool(MOBILE.search(label))
    if h=='news.qq.com': return bool(MOBILE.search(label)) and '官方' in label
    if h in ('www.bilibili.com','bilibili.com','space.bilibili.com'): return bool(MOBILE.search(label)) and '官方' in label
    return False

def dates(text,year,month=None):
    m=RANGE.search(text)
    if not m: return None
    a,mo,da,b,mb,db=m.groups(); mo,da,mb,db=map(int,(mo,da,mb,db))
    y=int(a or year)
    if not a and month==12 and mo==1: y+=1
    if not a and month==1 and mo==12: y-=1
    try:
        s=date(y,mo,da); e=date(int(b or (y+(mb<mo))),mb,db)
        return (s.isoformat(),e.isoformat()) if s<=e and (e-s).days<=400 else None
    except ValueError: return None

def category(t):
    for rx,c in [('机甲|機甲','機甲'),('皮肤|皮膚','皮膚'),('骑宠|騎寵','騎寵'),('宠物|寵物','寵物'),('座椅','座椅'),('名片','名片'),('套装|套裝|衣橱|衣櫥|美衣','服飾'),('赛车|賽車|[AST]车|[AST]車','賽車')]:
        if re.search(rx,t): return c
    return '福利' if re.search('福利|通行证|通行證|免费|免費|累登',t) else '其他'

def event(name, text, start, end, key):
    if not name or PC.search(name+' '+text) or not re.search(r'返场|返場|上新|首发|首發|抽取|抽奖|抽獎|寻宝|尋寶|累登|福利|通行证|通行證|免费|免費|上线|上線',name+' '+text): return None
    mode=next((v for k,v in MODES.items() if k in text or k in name),'活動')
    if '点券' in text or '點券' in text: mode='點券・'+mode
    # Do not infer prices, per-draw units, or pity from multi-item prose.
    return dict(id='auto-'+ident(name+'|'+start),name=name[:150],cat=category(name),mode=mode,kind='返場' if re.search('返场|返場',name) else '首發' if re.search('首发|首發|上新',name) else '福利' if category(name)=='福利' else '活動',start=start,end=end,unit='',price=None,units=None,pity=None,source=key,notes='自動收錄；價格、保底及活動細則請核對原文。')

def archive_records(html):
    soup=BeautifulSoup(html,'html.parser'); records=[]; head=None; parts=[]
    for tag in soup(['script','style','noscript','svg']): tag.decompose()
    for node in soup.find_all(string=True):
        t=' '.join(str(node).split())
        if not t: continue
        m=HEADER.fullmatch(t)
        if m: head=m; parts=[]; continue
        a=node.find_parent('a')
        if a and ('来源' in a.get_text() or '來源' in a.get_text()):
            label=' '.join(a.stripped_strings); url=urllib.parse.urljoin(ARCHIVE,a.get('href',''))
            if head and parts and allowed(url,label): records.append((head.group(1),head.group(2),parts[:],url,label))
            head=None; parts=[]; continue
        if head and not a: parts.append(t)
    return records

def parse_archive(html):
    events=[]; news=[]; sources={}
    for start,end,parts,url,label in archive_records(html):
        name=parts[0]; body=' '.join(parts[1:]); text=name+' '+body
        if PC.search(text): continue
        key='archive-'+ident(url+'|'+start+'|'+name)
        sources[key]=dict(name='手遊活動檔案・'+name[:90],url=url,level='官方轉述',date='')
        news.append(dict(id=key,title=name[:150],url=url,level='官方轉述',date=start))
        # Dated cards have explicit event date ranges. Timeline posts are publication dates, not start dates.
        if end and not re.search(r'推定|推测|推測|未公布.*结束|未公布.*結束',body):
            e=event(name,body,start,end,key)
            if e: events.append(e)
        # Weekly digest: extract each independently dated numbered item; skip compound entries with multiple date spans.
        elif not end and re.search(r'[①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮]',body):
            for part in re.split(r'[①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮]',body)[1:]:
                if len(list(RANGE.finditer(part)))!=1: continue
                m=RANGE.search(part); de=dates(part,int(start[:4]),int(start[5:7]))
                title=part[:m.start()].strip(' ：:，,；;。') if m else ''
                if de and title and len(title)<=90:
                    e=event(title,part,*de,key)
                    if e: events.append(e)
    return events,news,sources,len(archive_records(html))

def search_news(query,source):
    url='https://www.bing.com/search?'+urllib.parse.urlencode({'q':query,'format':'rss','setlang':'zh-CN','cc':'CN'})
    root=ET.fromstring(fetch(url)); out=[]
    for it in root.findall('.//item')[:12]:
        title=it.findtext('title','').strip(); link=it.findtext('link','').strip(); h=hostname(link)
        if not title or PC.search(title) or urllib.parse.urlparse(link).scheme!='https': continue
        if source=='佛系明珠' and not (h in ('www.sina.cn','sina.cn') and re.fullmatch(r'/news/detail/\d+\.html',urllib.parse.urlparse(link).path)): continue
        if source=='手遊官方' and h not in ('news.qq.com','speedm.qq.com','fcsy.qq.com'): continue
        try:
            soup=BeautifulSoup(fetch(link),'html.parser'); text=' '.join(soup.stripped_strings)[:16000]
            # Only original author/platform evidence, not mixed search snippets.
            if source=='佛系明珠':
                lead=text[:1200]
                if not re.search(r'佛系明珠\s+\d{2}-\d{2}-\d{2}',lead) or not MOBILE.search(lead) or PC.search(lead): continue
                level='玩家爆料'
            else:
                lead=text[:2500]
                if not MOBILE.search(lead) or PC.search(lead) or (h=='news.qq.com' and 'QQ飞车手游官方账号' not in lead): continue
                level='官方資訊'
            out.append(dict(id='news-'+ident(link),title=title[:150],url=link,level=level,date=''))
        except Exception as exc: print('article skipped:',type(exc).__name__,file=sys.stderr)
    return out

def merge(old,events,news,sources):
    existing={e['id']:e for e in old['events']}
    # Match normalized title + start, avoid overwriting curated values and preserve wish IDs.
    def norm(t): return re.sub(r'[\W_]|限时返场|限時返場|首发|首發|上新|套装|套裝','',t).lower()
    for e in events:
        duplicates=[x for x in existing.values() if x['start']==e['start'] and (x['id']==e['id'])]
        if not duplicates: existing[e['id']]=e
        else:
            target=duplicates[0]
            for k,v in e.items():
                if target.get(k) in (None,'') and v not in (None,''):target[k]=v
    images={(x['cat'],x['name']):(x.get('image'),x.get('imageSource'),x.get('imageNote')) for x in existing.values() if x.get('image')}
    for x in existing.values():
        if not x.get('image') and (x['cat'],x['name']) in images:
            im,src,note=images[(x['cat'],x['name'])]; x.update(image=im,imageSource=src or x['source'],imageNote='同名物品歷史外觀圖，非當期海報')
    old['events']=sorted(existing.values(),key=lambda e:(e['start'],e['id']))
    old['sources'].update(sources)
    # Keep source entries used by events, plus the hand-curated links.
    used={e['source'] for e in old['events']} | {e.get('imageSource') for e in old['events']}
    old['sources']={k:v for k,v in old['sources'].items() if k in used or not k.startswith('archive-')}
    items={n['id']:n for n in old.get('news',[])}; items.update({n['id']:n for n in news}); old['news']=sorted(items.values(),key=lambda n:n.get('date','') or '')[-3000:]
    return old

def main():
    old=json.loads(DATA.read_text()); now=stamp(); state={}; events=[]; news=[]; sources={}
    try:
        events,news,sources,n=parse_archive(fetch(ARCHIVE))
        if n<2: raise ValueError('archive markup or platform validation changed')
        state['活動檔案']={'ok':True,'count':n}
        old['lastActivitySync']=now
    except Exception as exc: state['活動檔案']={'ok':False,'error':type(exc).__name__}
    for name,query in [('佛系明珠','site:sina.cn/news/detail/ 佛系明珠 QQ飞车手游'),('手遊官方','site:news.qq.com QQ飞车手游 官方账号 活动 返场')]:
        try:
            found=search_news(query,name); news.extend(found)
            state[name]={'ok':bool(found),'count':len(found)}
        except Exception as exc: state[name]={'ok':False,'error':type(exc).__name__}
    try:
        from history import discover
        he, hs, state["歷史返場搜尋"] = discover(old); events.extend(he); sources.update(hs)
    except Exception as exc: state["歷史返場搜尋"]={"ok":False,"error":type(exc).__name__}
    try:
        from crossweb import discover as cross_discover
        ce,cn,cs,st=cross_discover(old);events.extend(ce);news.extend(cn);sources.update(cs)
        state.update({'跨站・'+k:v for k,v in st.items()})
    except Exception as exc:state['跨站搜尋']={'ok':False,'error':type(exc).__name__}
    previous_ids={e['id'] for e in old['events']}; previous_state=old.get('sync',{}).get('sources',{}); merge(old,events,news,sources)
    from organize import build
    build(old)
    try:
        from enrich import run
        state['圖片補查']=run(old)
    except Exception as exc:state['圖片補查']={'ok':False,'error':type(exc).__name__}
    try:
        from itemdex import run as dex_run
        state['獨立物品圖鑑']=dex_run(old)
    except Exception as exc:state['獨立物品圖鑑']={'ok':False,'error':type(exc).__name__}
    try:
        from bulk_catalog import run as bulk_run
        state['圖鑑批量與影片補查']=bulk_run(old)
    except Exception as exc:state['圖鑑批量與影片補查']={'ok':False,'error':type(exc).__name__}
    try:
        from video_frames import run as frames_run
        state['可授權影片擷取']=frames_run(old)
    except Exception as exc:state['可授權影片擷取']={'ok':False,'error':type(exc).__name__}
    build(old)
    old['schemaVersion']=8
    for k,v in state.items():
        v['lastSuccess']=now if v.get('ok') else previous_state.get(k,{}).get('lastSuccess','')
    old['changes']=(old.get('changes',[])+[{'at':now,'added':len({e['id'] for e in old['events']}-previous_ids),'quality':old['quality']}])[-60:]
    if {e['id'] for e in old['events']}-previous_ids: old['updated']=now[:10]
    old['sync']={'checkedAt':now,'sources':state,'platform':'cn-mobile'}
    DATA.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(old['sync'],ensure_ascii=False))
if __name__=='__main__': main()
