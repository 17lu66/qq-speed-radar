"""V8: structured mobile catalogue imports, paginated discovery and video evidence.
Sources are public CN-mobile indexes, never PC indexes. No access-control bypass.
"""
import json,re,urllib.parse as u,urllib.request,concurrent.futures
from bs4 import BeautifulSoup
from itemdex import add,key,merge_dex,wiki,media_url,classify,body_of,image_of
from organize import norm
from update import PC,MOBILE,fetch,stamp
def wiki_module(t):return 'https://wiki.biligame.com/qqspeed/'+u.quote(t,safe='/:@')
QCAR=wiki_module('模块:QCar/data/@all.json'); QINDEX=wiki_module('模块:QCar/data/@index.json'); QLIST=wiki_module('QQ飞车手游:QCar JSON Data')
API='https://wiki.biligame.com/qqspeed/api.php'
CATALOGS={'賽車':'赛车图鉴','寵物':'宠物图鉴','服飾':'套装图鉴','賽道':'赛道图鉴','座椅':'座椅图鉴','稱號':'荣誉称号','其他':'个性化装饰'}
OLD_INDEX={'賽車':'https://news.4399.com/qqfc/saiche/','服飾':'https://news.4399.com/qqfc/shizhuang/'}
# Strictly scoped structured source, no assumption that its snapshot is exhaustive.
def qcar_rows(obj):
    if isinstance(obj,list):
        for x in obj:
            if isinstance(x,dict) and isinstance(x.get('name'),str) and str(x.get('class','')).upper() in ('T','A','B','C','D','M','M1','M2','X','L','S'):yield x
            elif isinstance(x,(dict,list)):yield from qcar_rows(x)
    elif isinstance(obj,dict):
        if isinstance(obj.get('name'),str) and str(obj.get('class','')).upper() in ('T','A','B','C','D','M','M1','M2','X','L','S'):yield obj
        else:
            for x in obj.values():
                if isinstance(x,(dict,list)):yield from qcar_rows(x)
def qcar_read(raw):
    try:return list(qcar_rows(json.loads(raw)))
    except (ValueError,TypeError):
        soup=BeautifulSoup(raw,'html.parser'); out=[]
        for el in soup.select('#mw-content-text pre,#mw-content-text .mw-json'):
            try:out+=list(qcar_rows(json.loads(el.get_text())))
            except ValueError:pass
        return out

def qcar_import(rows):
    out={}
    for x in rows:
        n=x['name'].strip();cl=str(x['class']).upper();cat='機甲' if cl=='T' else '賽車';src=wiki_module('模块:QCar/data/'+n+'.json')
        p=x.get('primaryView');m=p if isinstance(p,str) and media_url(p) else None
        facts={k:x[k] for k in ('baseSpeed','cBoostSpeed','wBoostSpeed','cDurationSeconds','wDurationSeconds','accelerationSeconds180','boostSpouts','driftEnergyEfficiency') if isinstance(x.get(k),(int,float)) and not isinstance(x[k],bool)}
        r=add(out,cat,n,src,m,grade=cl,specs=facts,indexSource=QCAR)
        if not r:continue
        for skin in x.get('skins',[]) if isinstance(x.get('skins'),list) else []:
            if not isinstance(skin,dict) or not isinstance(skin.get('name'),str):continue
            sn=skin['name'].strip();full=sn if norm(sn).startswith(norm(n)) else n+' '+sn
            v=skin.get('primaryView') or skin.get('image');add(out,'賽車皮膚',full,src,v if isinstance(v,str) and media_url(v) else None,parentCar=n,grade=cl,indexSource=QCAR)
    return list(out.values())

def qcar_names(raw):
    soup=BeautifulSoup(raw,'html.parser');body=soup.select_one('#mw-content-text') or soup;out={}
    for a in body.select('a[href]'):
        url=u.urljoin(QLIST,a['href']);p=u.urlsplit(url);m=re.fullmatch(r'/qqspeed/(?:模块:|Module:)QCar/data/([^/]+)\.json',u.unquote(p.path))
        if p.hostname!='wiki.biligame.com' or not m or m[1].startswith('@'):continue
        add(out,'賽車',m[1],url,indexSource=QLIST)
    return list(out.values())

def old_cards(raw,url,cat):
    soup=BeautifulSoup(raw,'html.parser');title=soup.title.get_text(' ',strip=True) if soup.title else ''
    if not MOBILE.search(title) or PC.search(title):return []
    out={}
    for a in soup.select('a[href]'):
        p=u.urlsplit(u.urljoin(url,a['href']));im=a.find('img');n=a.get_text(' ',strip=True) or (im.get('alt','') if im else '')
        if not im or p.hostname!='news.4399.com' or not re.fullmatch(r'/qqfc/[^?]+/m/\d+\.html',p.path):continue
        n=n.strip();
        if not 2<=len(n)<=35 or re.search(r'攻略|大全|下载|新闻|专区|礼包|怎么样|如何|图鉴|活动|返场',n) or PC.search(n):continue
        if cat=='服飾':
            c=next((c for suff,c in [('羽翼','翅膀'),('发饰','髮型'),('上装','上衣'),('下装','下裝'),('鞋','鞋子'),('手杖','手持'),('表情','表情'),('套装','服飾'),('服饰','服飾'),('礼服','服飾'),('礼裙','服飾')] if n.endswith(suff)),None)
            if not c:continue
        else:c=cat
        grade=re.search(r'/saiche/([sabcd])/m/',p.path,re.I);add(out,c,n,u.urlunsplit(p),image_of(im,url),indexSource=url,grade=grade[1].upper() if grade else None)
    return list(out.values())

def category_members(raw):
    j=json.loads(raw);return j.get('query',{}).get('categorymembers',[]),j.get('continue',{})

def wiki_category(cat,title,cursor):
    # MediaWiki public API continuation, no arbitrary page-count limit; resume next run.
    params={'action':'query','list':'categorymembers','cmtitle':'Category:'+title,'cmlimit':'100','cmtype':'page','cmnamespace':'0','format':'json',**cursor}
    members,nxt=category_members(fetch(API+'?'+u.urlencode(params)));out={}
    for p in members:
        n=p.get('title','');
        if not isinstance(n,str) or not 2<=len(n)<=35 or re.search('图鉴|攻略|数据表|排行榜|说明|规则|分类|首页|[：:]|编辑|测试',n):continue
        add(out,cat,n,wiki(n),indexSource=wiki('分类:'+title))
    return list(out.values()),nxt

# Video title + thumbnail is only a reference cover, not a verified frame.
VIDEO_HOSTS={'www.bilibili.com','www.douyin.com','www.huya.com','www.sina.cn','sina.cn','news.17173.com','game.xiaomi.com','speedm.qq.com','fcsy.qq.com'}
def exact_video_title(title,n):
    if PC.search(title) or not MOBILE.search(title):return False
    a=norm(title);b=norm(n);return len(b)>=2 and b in a and bool(re.search('展示|实机|实录|体验|预览|开场|试跑|皮肤|外观',title)) and not re.search('合集|全角色|盘点|多款|对比|排行|全部|混剪|抽奖|攻略|评测|教学|赛道记录|实战',title)

def video_metadata(raw,url,n):
    p=u.urlsplit(url)
    if p.hostname not in VIDEO_HOSTS:return None
    s=BeautifulSoup(raw,'html.parser');t=s.select_one('meta[property="og:title"]');title=t.get('content','') if t else s.title.get_text(' ',strip=True) if s.title else ''
    if not exact_video_title(title,n):return None
    im=s.select_one('meta[property="og:image"],meta[name="twitter:image"]');v=u.urljoin(url,im.get('content','')) if im else ''
    from video_frames import discover
    return {'url':url,'title':title[:160],'cover':v if media_url(v) else '', 'kind':'展示影片／封面待核對',**discover(raw,lambda t:isinstance(t,str) and exact_video_title(t,n))}

def image_info(raw):
    obj=json.loads(raw);rows=obj.get('query',{}).get('pages',[])
    if isinstance(rows,dict):rows=list(rows.values())
    result={}
    for row in rows:
        name=row.get('title','');info=row.get('imageinfo') or []
        if not isinstance(name,str) or not name.startswith(('File:','文件:')) or not info:continue
        url=info[0].get('url','')
        if media_url(url):result[norm(name.split(':',1)[1])]=url
    return result

def fill_wiki_images(data,items,now):
    attempts=data.setdefault('wikiFileAttempts',{})
    # Exact file titles are queried in batches; unverified guesses are never shown.
    pending=[x for x in items if not x.get('media') and any('wiki.biligame.com/qqspeed/' in y for y in x.get('sources',[])) and attempts.get(x['id'],'')[:10]!=now[:10]]
    pending.sort(key=lambda x:(x['cat'] not in ('賽車','機甲','開場秀'),attempts.get(x['id'],''),x['name']))
    todo=pending[:160];jobs=[]
    for ext in ('.png','.jpg'):
        for i in range(0,len(todo),40):jobs.append((ext,todo[i:i+40]))
    def work(job):
        ext,batch=job;names=['File:'+x['name']+ext for x in batch]
        try:
            raw=fetch(API+'?'+u.urlencode({'action':'query','prop':'imageinfo','iiprop':'url','titles':'|'.join(names),'format':'json','formatversion':2}))
            return ext,batch,image_info(raw),True
        except Exception:return ext,batch,{},False
    count=0;successful=set();requests=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for ext,batch,images,ok in pool.map(work,jobs):
            if ok:requests+=1;successful.update(x['id'] for x in batch)
            for x in batch:
                url=images.get(norm(x['name']+ext))
                if not url or any(m['url']==url for m in x.get('media',[])):continue
                x.setdefault('media',[]).append({'url':url,'source':wiki('File:'+x['name']+ext),'kind':'同名圖鑑檔案'});count+=1
    for id in successful:attempts[id]=now
    return {'ok':requests>0 or not todo,'count':count,'attempted':len(todo),'requestsSucceeded':requests}

def archive_links(raw,url):
    soup=BeautifulSoup(raw,'html.parser');out=[]
    for a in soup.select('a[href]'):
        text=a.get_text(' ',strip=True);link=u.urljoin(url,a['href']);p=u.urlsplit(link)
        if p.hostname!='news.17173.com' or PC.search(text):continue
        if not re.fullmatch(r'/(?:z/qqfcsy/)?content/\d{8}/[^/]+\.shtml',p.path):continue
        if '/z/qqfcsy/' not in p.path and not MOBILE.search(text):continue
        if re.search('赛车|赛道|宠物|套装|返场|活动|开场|皮肤|时装|展示|上新|首发|座椅|道具|福利|名片|个性化',text):out.append(link)
    return list(dict.fromkeys(out))

def archive_import(data,now):
    from itemdex import article_items
    from crossweb import parse
    state=data.setdefault('archiveSweep',{});cursor=state.get('cursor',1);visited=state.setdefault('visited',{});pending=state.setdefault('pending',[]);pages=0
    # First page is refreshed every run; historical pages progress rather than restarting.
    indexes=['https://news.17173.com/z/qqfcsy/list/list-yxzl.shtml','https://news.17173.com/z/qqfcsy/list/list-yxzl_'+str(cursor)+'.shtml','https://news.17173.com/z/qqfcsy/list/list-yxsp_'+str(cursor)+'.shtml']
    for url in indexes:
        try:
            links=archive_links(fetch(url),url);pending.extend(x for x in links if x not in visited);pages+=bool(links)
        except Exception:pass
    if pages>=2:state['cursor']=cursor+1
    pending=list(dict.fromkeys(x for x in pending if x not in visited));batch=pending[:16];state['pending']=pending[16:]
    def work(url):
        try:
            raw=fetch(url);r=article_items(raw,url);events,news,sources=parse(raw,url);return url,r,events,news,sources,True
        except Exception:return url,[],[],None,{},False
    found=[];events=[];news=[];sources={};ok=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as p:
        for url,r,ev,n,s,success in p.map(work,batch):
            if success:visited[url]=now;ok+=1
            else:state['pending'].append(url)
            found.extend(r);events.extend(ev);sources.update(s)
            if n:news.append(n)
    if events or news:
        from update import merge
        merge(data,events,news,sources)
    return found,{'ok':bool(pages or ok),'count':len(found),'articles':ok,'events':len(events),'nextPage':state['cursor'] if 'cursor' in state else cursor,'pending':len(state['pending'])}

def run(data):
    from itemdex import INDEXES,wiki_items
    from crossweb import search
    now=stamp();state=data.setdefault('bulkState',{});found=[];results={}; old=data.get('itemDex',[])
    def get(label,fn):
        try:
            r=fn();results[label]={'ok':bool(r),'count':len(r)};found.extend(r)
        except Exception as e:results[label]={'ok':False,'error':type(e).__name__,'count':0}
    def structured():
        try:
            rows=qcar_read(fetch(QCAR+'?action=raw'))
            if rows:return qcar_import(rows)
        except Exception:pass
        j=json.loads(fetch(API+'?'+u.urlencode({'action':'query','prop':'revisions','rvprop':'content','rvslots':'main','titles':'模块:QCar/data/@all.json','format':'json','formatversion':2})))
        pages=j.get('query',{}).get('pages',[]);rows=[]
        for page in pages:
            for rev in page.get('revisions',[]):rows+=qcar_read(rev.get('slots',{}).get('main',{}).get('content',''))
        return qcar_import(rows)
    get('QCar完整JSON',structured)
    get('QCar名稱索引',lambda:qcar_names(fetch(QLIST)))
    # Separate indexes for objects that never appeared in an event article.
    def index(job):
        cat,title=job;url=wiki(title)
        try:return title,wiki_items(fetch(url),url,cat),None
        except Exception as e:return title,[],type(e).__name__
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
        for title,rows,error in p.map(index,CATALOGS.items()):
            results[title]={'ok':bool(rows),'count':len(rows),'error':error};found.extend(rows)
    for cat,url in OLD_INDEX.items():get('4399 '+cat,lambda:old_cards(fetch(url),url,cat))
    # Only known public mobile Wiki categories. Empty categories are reported, never fabricate names.
    for cat,title in [('賽車','赛车'),('賽車皮膚','赛车皮肤'),('寵物','宠物'),('騎寵','骑宠'),('服飾','套装'),('座椅','座椅'),('開場秀','开场show')]:
        try:
            cur=state.get('cursors',{}).get(title,{})
            rows,nxt=wiki_category(cat,title,cur);state.setdefault('cursors',{})[title]=nxt;found.extend(rows);results['分類 '+title]={'ok':bool(rows),'count':len(rows),'more':bool(nxt)}
        except Exception as e:results['分類 '+title]={'ok':False,'count':0,'error':type(e).__name__}
    ar,results['歷史資料逐頁掃描']=archive_import(data,now);found.extend(ar)
    # A structured grade is stronger than an old generic car classification. Preserve all evidence.
    grades={norm(x['name']):x['cat'] for x in found+old if x.get('grade') and x['cat'] in ('賽車','機甲')}
    for x in found+old:
        if x['cat'] in ('賽車','機甲') and norm(x['name']) in grades:x['cat']=grades[norm(x['name'])]
    merged=merge_dex(old,found);known={key(x['cat'],x['name']):x for x in merged}
    results['BWIKI批量圖片']=fill_wiki_images(data,merged,now)
    # Fair rotating video queue; search results alone are not treated as an item or picture.
    attempts=data.setdefault('videoAttempts',{});todo=sorted([x for x in merged if not x.get('media') and not x.get('videos') and attempts.get(x['id'],'')[:10]!=now[:10]],key=lambda x:(x['cat']!='開場秀',attempts.get(x['id'],'')))[:12]
    def look(x):
        try:urls=search('Bing','QQ飞车手游 '+x['name']+' 实机 展示 视频 -端游 -电脑版')
        except Exception:urls=[]
        for url in urls[:6]:
            if u.urlsplit(url).hostname not in VIDEO_HOSTS or not url.startswith('https://'):continue
            try:
                m=video_metadata(fetch(url),url,x['name'])
                if m:return x,m
            except Exception:continue
        return x,None
    count=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
        for x,m in p.map(look,todo):
            attempts[x['id']]=now
            if m:x['videos']=[m];count+=1
    data['itemDex']=merged;state['last']=now;state['sources']=results
    return {'ok':any(x['ok'] for x in results.values()),'count':len(merged)-len(old),'total':len(merged),'videoCandidates':count,'videoAttempted':len(todo),'sources':results}
