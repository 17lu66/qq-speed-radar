"""Bounded public mobile-only archival discovery; no login or bypass."""
import re, urllib.parse, xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from datetime import date
from update import fetch, dates, category, ident, PC, MOBILE, MODES
HOST='news.17173.com'
SEEDS=['https://news.17173.com/z/qqfcsy/content/01132020/232353074.shtml','https://news.17173.com/z/qqfcsy/content/12272020/162121142_1.shtml','https://news.17173.com/content/02082025/203027210.shtml','https://news.17173.com/content/10032026/224905135.shtml','https://news.17173.com/content/12012026/111125134.shtml']
def parse_article(raw,url):
    soup=BeautifulSoup(raw,'html.parser'); h=soup.find('h1')
    if not h:return []
    title=h.get_text(' ',strip=True)
    # Verify the author by explicit mobile title or author line adjacent to headline.
    body=soup.select_one('.article-content, .gb-final-mod-article, #articleContent, .article') or soup
    lead=' '.join(soup.stripped_strings); pos=lead.find(title); lead=lead[pos:pos+500] if pos>=0 else ''
    if PC.search(title) or not MOBILE.search(lead):return []
    m=re.search(r'/content/(\d{2})(\d{2})(20\d{2})/',url)
    if not m:return []
    month,_,year=map(int,m.groups()); result=[]; heading=''; image=''
    for el in body.find_all(['p','h2','h3','h4','img']):
        if el.name=='img':
            u=urllib.parse.urljoin(url,el.get('data-src') or el.get('src') or '')
            if result and not result[-1].get('image') and urllib.parse.urlparse(u).hostname=='i.17173cdn.com':
                # Unmatched pictures are not automatically attached; article link provides gallery.
                pass
            continue
        t=' '.join(el.stripped_strings)
        if not t or PC.search(t):continue
        matches=list(re.finditer(r'(?:(?:20\d{2})年)?\d{1,2}月\d{1,2}日?\s*[-–—~～至到]\s*(?:(?:20\d{2})年)?\d{1,2}月\d{1,2}日?',t))
        if not matches:
            if 3<=len(t)<=65 and re.search('返场|返場|回归|回歸',t):heading=t
            continue
        if len(matches)!=1:continue
        de=dates(t,year,month)
        if not de:continue
        name=heading or t[matches[0].end():].split('，')[0].split('！')[0].strip(' ，、！')
        if not name or len(name)>65 or not re.search('返场|返場|回归|回歸',name):continue
        if not (date(year,month,1).year-1<=int(de[0][:4])<=year+1):continue
        mode=next((v for k,v in MODES.items() if k in t or k in name),'活動')
        key='history-'+ident(url)
        result.append(dict(id='histauto-'+ident(name+'|'+de[0]),name=name,cat=category(name),mode=mode,kind='返場',start=de[0],end=de[1],source=key,unit='',price=None,units=None,pity=None,notes='歷史媒體轉載；詳細獎池與圖片請看原文。'))
        heading=''
    return result

def discover(old):
    # Rotate years so each run looks at a different historical period. Search engine coverage is incomplete.
    from datetime import datetime,timezone
    yr=2017+(datetime.now(timezone.utc).toordinal()*12+datetime.now(timezone.utc).hour//2)%max(1,datetime.now(timezone.utc).year-2017+1)
    q=f'site:news.17173.com QQ飞车手游 返场 活动 {yr}年'
    seen=set(old.get('historyVisited',[])); urls=list(SEEDS)
    try:
        idx='https://news.17173.com/z/qqfcsy/morelist/12162019/144122107.shtml'
        soup=BeautifulSoup(fetch(idx),'html.parser')
        for a in soup.select('a[href]'):
            t=a.get_text(' ',strip=True);url=urllib.parse.urljoin(idx,a['href'])
            if re.search('返场|返場|首发|首發|活动|活動|抽奖|抽獎|福利|机甲|機甲',t) and '/z/qqfcsy/content/' in url and not PC.search(t):urls.append(url)
    except Exception:pass
    try:
        rss=ET.fromstring(fetch('https://www.bing.com/search?'+urllib.parse.urlencode({'q':q,'format':'rss','setlang':'zh-CN','cc':'CN'})))
        urls.extend(i.findtext('link','') for i in rss.findall('.//item')[:12])
    except Exception: pass
    events=[]; sources={}; attempts=0; success=0
    for u in dict.fromkeys(urls):
        if u in seen or attempts>=5:continue
        p=urllib.parse.urlparse(u)
        if p.scheme!='https' or p.hostname!=HOST or not re.fullmatch(r'/(?:z/qqfcsy/)?content/\d{8}/\d+(?:_\d+)?\.shtml',p.path):continue
        attempts+=1
        try:
            es=parse_article(fetch(u),u)
            if es:
                success+=1;events.extend(es);seen.add(u)
                sources[es[0]['source']]=dict(name='手遊歷史返場報導',url=u,level='媒體轉載',date='')
        except Exception:continue
    old['historyVisited']=sorted(seen)[-2000:]
    return events,sources,{'ok':success>0,'count':len(events),'attempted':attempts,'year':yr}
