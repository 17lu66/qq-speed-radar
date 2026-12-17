"""Public discovery; search snippets are never promoted to activities or pity values."""
import re, urllib.parse as u, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta, date
from bs4 import BeautifulSoup
from update import fetch, PC, MOBILE, RANGE, dates, event, ident
from history import parse_article as parse_17173
TZ=timezone(timedelta(hours=8))
HOSTS={'speedm.qq.com':'手遊官網','fcsy.qq.com':'手遊官網','pd.qq.com':'官方頻道','news.qq.com':'騰訊新聞','news.17173.com':'17173','www.17173.com':'17173','bbs.4399.cn':'4399','news.4399.com':'4399','m.ali213.net':'遊俠','www.ali213.net':'遊俠','www.sina.cn':'新浪微博','sina.cn':'新浪微博','weibo.com':'微博','www.weibo.com':'微博','www.bilibili.com':'B站','wiki.biligame.com':'BWIKI','www.douyin.com':'抖音','www.taptap.cn':'TapTap','www.taptap.com':'TapTap','game.xiaomi.com':'小米遊戲','m.3839.com':'好游快爆','www.eryou-wiki.com':'手遊檔案','post.smzdm.com':'什麼值得買'}
SEEDS=['https://news.17173.com/content/12012026/111125134.shtml','https://www.sina.cn/media/6437266238','https://www.douyin.com/video/7719239779897016201','https://news.17173.com/content/05052025/153304548.shtml','https://news.17173.com/content/05132025/174203265.shtml','https://news.17173.com/content/05102025/173004708.shtml','https://www.sina.cn/news/detail/5370922610463765.html','https://game.xiaomi.com/viewpoint/1359077112_1706772970467_100','https://www.douyin.com/video/7714553717432929572','https://wiki.biligame.com/qqspeed/%E4%BA%91%E9%80%8D','https://wiki.biligame.com/qqspeed/%E5%A5%96%E6%B1%A0%E6%95%B0%E6%8D%AE']
def valid_url(url):
    try:
        p=u.urlsplit(url); h=p.hostname
        if p.scheme!='https' or p.username or p.password or p.port not in (None,443) or h not in HOSTS:return False
        if h=='pd.qq.com' and not p.path.startswith('/g/qqspeedm/'):return False
        if h=='wiki.biligame.com' and not p.path.startswith('/qqspeed/'):return False
        return bool(p.path and p.path!='/')
    except ValueError:return False

def search(engine,q):
    if engine=='Bing':
        root=ET.fromstring(fetch('https://www.bing.com/search?'+u.urlencode({'q':q,'format':'rss','setlang':'zh-CN','cc':'CN'})))
        return [x.findtext('link','') for x in root.findall('.//item')[:15]]
    soup=BeautifulSoup(fetch('https://html.duckduckgo.com/html/?'+u.urlencode({'q':q,'kl':'cn-zh'})),'html.parser')
    links=[]
    for a in soup.select('a.result__a')[:15]:
        link=u.urljoin('https://duckduckgo.com',a.get('href','')); p=u.urlsplit(link)
        if p.hostname in ('duckduckgo.com','www.duckduckgo.com'):link=u.parse_qs(p.query).get('uddg',[''])[0]
        links.append(link)
    if not links:raise ValueError('no search results or access restricted')
    return links

def publication(soup,url):
    for selector in ['meta[property="article:published_time"]','meta[name="pubdate"]','meta[name="publishdate"]','meta[itemprop="datePublished"]','time[datetime]']:
        t=soup.select_one(selector)
        if t:
            v=t.get('content') or t.get('datetime') or ''; m=re.search(r'(20\d\d)[-/](\d{1,2})[-/](\d{1,2})',v)
            if m:
                try:return date(*map(int,m.groups())).isoformat()
                except ValueError:pass
    m=re.search(r'/content/(\d{2})(\d{2})(20\d{2})/',url)
    if m:
        try:return date(int(m[3]),int(m[1]),int(m[2])).isoformat()
        except ValueError:pass
    return ''

def parse(raw,url):
    if not valid_url(url):return [],None,{}
    soup=BeautifulSoup(raw,'html.parser'); h=u.urlsplit(url).hostname
    heading=soup.find('h1'); og=soup.select_one('meta[property="og:title"]'); title=(heading.get_text(' ',strip=True) if heading else (og.get('content','') if og else (soup.title.get_text(' ',strip=True) if soup.title else '')))
    body=soup.select_one('#articleContent,.article-content,.gb-final-mod-article,.article-body,.article_content,.article,.post-content,article,#mw-content-text,main') or soup
    for t in body(['script','style','noscript','nav','footer','aside']):t.decompose()
    lead=' '.join(body.stripped_strings)[:1800]; wiki=h=='wiki.biligame.com' and u.urlsplit(url).path.startswith('/qqspeed/')
    if not title or PC.search(title) or PC.search(lead) or not (MOBILE.search(title+' '+lead) or wiki or h in ('speedm.qq.com','fcsy.qq.com','pd.qq.com')):return [],None,{}
    if not re.search('返场|返場|上新|首发|首發|寻宝|尋寶|奖池|獎池|保底|活动|活動|概率|爆料|回归|回歸',title+' '+lead):return [],None,{}
    pub=publication(soup,url); key='cross-'+ident(url); official=h in ('speedm.qq.com','fcsy.qq.com','pd.qq.com'); level='官方資訊' if official else '玩家資料／待核對' if wiki or h in ('www.sina.cn','sina.cn','weibo.com','www.weibo.com','www.bilibili.com','www.douyin.com') else '媒體轉述'
    if '佛系明珠' in lead and h in ('www.sina.cn','sina.cn','weibo.com','www.weibo.com'):level='佛系明珠爆料'
    news=dict(id=key,title=title[:150],url=url,level=level,date=pub)
    src={key:dict(name=HOSTS[h]+'・'+title[:100],url=url,level=level,date=pub)}
    events=[]
    # Only articles with an explicit publication year and independent, explicitly dated entries.
    # Social posts, multi-game digests and Wiki pages remain leads, not calendar records.
    if h=='news.17173.com':
        try:
            for e in parse_17173(raw,url):e['source']=key;events.append(e)
        except Exception:pass
    if pub and (official or h in ('news.17173.com','bbs.4399.cn','news.4399.com','m.ali213.net','www.ali213.net')):
        heading=''; image=''
        for el in body.find_all(['h2','h3','h4','p','img']):
            if el.name=='img':
                # No guessed product association; only explicit alt containing the exact heading.
                alt=el.get('alt',''); v=u.urljoin(url,el.get('data-src') or el.get('src') or '')
                if heading and len(heading)>=4 and heading in alt and u.urlsplit(v).scheme=='https':image=v
                continue
            t=' '.join(el.stripped_strings)
            if not t or PC.search(t):continue
            matches=list(RANGE.finditer(t))
            if not matches:
                if 4<=len(t)<=55 and re.search('返场|返場|首发|首發|上新|回归|回歸',t):heading=t;image=''
                continue
            if len(matches)!=1 or not heading or not re.search('活动时间|活動時間|返场|返場|首发|首發|上新|回归|回歸',t):continue
            de=dates(t,int(pub[:4]),int(pub[5:7]));
            if not de:continue
            e=event(heading,t,*de,key)
            if not e:continue
            e['notes']='原文具備活動日期；價格及保底未獨立核對。'
            if image:e.update(image=image,imageSource=key,imageNote='原文標註圖片')
            events.append(e);heading='';image=''
    return list({(e['name'],e['start']):e for e in events}.values()),news,src

def discover(old):
    now=datetime.now(TZ); slot=now.toordinal()*12+now.hour//2; yr=2017+slot%max(1,now.year-2017+1)
    groups=['site:news.17173.com OR site:news.4399.com OR site:m.ali213.net','site:weibo.com OR site:sina.cn OR site:douyin.com','site:bilibili.com OR site:wiki.biligame.com','site:speedm.qq.com OR site:pd.qq.com OR site:news.qq.com','site:taptap.cn OR site:game.xiaomi.com OR site:m.3839.com']
    base='QQ飞车手游 -端游 -电脑版 -极速领域'; active=[e for e in old.get('events',[]) if e.get('end','')>=now.date().isoformat()]; item=active[slot%len(active)]['name'].split('／')[0] if active else '机甲珍宝'
    queries=[base+' 最新 活动 返场 '+now.strftime('%Y年%m月'),base+' 返场 '+str(yr)+'年'+str((slot//max(1,now.year-2017+1))%12+1)+'月',base+' '+item+' 保底 奖池 历史',base+' 佛系明珠 爆料',base+' 活动 '+groups[slot%len(groups)]]
    jobs=[(engine,q) for engine in ('Bing','DuckDuckGo') for q in queries]; states={k:{'ok':False,'count':0,'queries':0,'failed':0} for k in ('Bing','DuckDuckGo')}; urls=list(SEEDS)
    def run(job):
        try:return job[0],search(*job),False
        except Exception:return job[0],[],True
    with ThreadPoolExecutor(max_workers=5) as pool:
        for engine,links,failed in pool.map(run,jobs):
            s=states[engine];s['queries']+=1;s['failed']+=int(failed);s['count']+=len(links);s['ok']|=not failed;urls.extend(links)
    visited=old.get('crossVisited',{}); candidates=[]; unique=set()
    for url in urls:
        if not valid_url(url) or url in unique:continue
        unique.add(url)
        if visited.get(url)==now.date().isoformat():continue
        candidates.append(url)
    # Balance across sites instead of consuming the entire budget on one provider.
    grouped={}
    for url in candidates:grouped.setdefault(HOSTS[u.urlsplit(url).hostname],[]).append(url)
    batch=[]
    while grouped and len(batch)<30:
        for name in list(grouped):
            if len(batch)>=30:break
            batch.append(grouped[name].pop(0))
            if not grouped[name]:del grouped[name]
    def load(url):
        try:return url,parse(fetch(url),url),False
        except Exception:return url,([],None,{}),True
    events=[];news=[];sources={}; checked=0; accepted=0
    with ThreadPoolExecutor(max_workers=5) as pool:
        for url,(es,n,ss),failed in pool.map(load,batch):
            name=HOSTS[u.urlsplit(url).hostname]; st=states.setdefault(name,{'ok':False,'count':0,'checked':0,'failed':0});st['checked']+=1;st['failed']+=int(failed);st['ok']|=not failed;checked+=1
            if not failed:visited[url]=now.date().isoformat()
            if n:news.append(n);accepted+=1;st['count']+=1
            events.extend(es);sources.update(ss)
    old['crossVisited']=dict(sorted(visited.items(),key=lambda p:p[1])[-3500:]);old['crossStats']={'year':yr,'item':item,'queries':len(jobs),'checked':checked,'accepted':accepted,'candidateCount':len(unique),'engines':states}
    return events,news,sources,states
