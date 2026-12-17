"""Independent public CN mobile item index; no fictional dates, no inferred ownership."""
import re,json,urllib.parse as u
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from organize import norm,name
from update import ident,PC,MOBILE,fetch,stamp,dates
ROOT=Path(__file__).resolve().parents[1]; WIKI='https://wiki.biligame.com/qqspeed/'
INDEXES={'賽車':'赛车图鉴','寵物':'宠物图鉴','服飾':'套装图鉴','賽道':'赛道图鉴','座椅':'座椅图鉴','稱號':'荣誉称号'}
CATS={'賽車':'赛车','機甲':'机甲','賽車皮膚':'赛车皮肤','寵物':'宠物','騎寵':'骑宠','寵物皮膚':'宠物皮肤','騎寵皮膚':'骑宠皮肤','車靈':'车灵','服飾':'套装','寶寶服飾':'宝宝套装','服飾配件':'服饰配饰','髮型':'发型','上衣':'上衣','下裝':'下装','鞋子':'鞋子','翅膀':'翅膀','手持':'手持','背飾':'背饰','頭飾':'头饰','開場秀':'开场show','動作':'动作','座椅':'座椅','名片':'名片','名片動作':'名片动作','變色名':'变色名','發言氣泡':'发言气泡','美甲':'美甲','紋身':'纹身','表情':'表情','個性皮膚':'个性化皮肤','頭像框':'头像框','戒指':'戒指','手鏈':'手链','稱號':'称号','飛飾':'飞饰','大噴':'大喷','車輪':'车轮','按鍵':'按键','特效':'特效','特殊場景':'特殊场景','姿勢':'pose','拖尾':'拖尾','ECU':'ECU','道具':'道具','貨幣':'货币','莊園':'庄园','賽道':'赛道','其他':'道具'}
ALIASES={'皮膚':'賽車皮膚'}
PREFIX=[('开场show','開場秀'),('开场秀','開場秀'),('开场舞','開場秀'),('机甲皮肤','賽車皮膚'),('赛车皮肤','賽車皮膚'),('宠物皮肤','寵物皮膚'),('骑宠皮肤','騎寵皮膚'),('魔法套装','服飾'),('幻生套装','服飾'),('动作套装','服飾'),('宝宝套装','寶寶服飾'),('双人座椅','座椅'),('单人座椅','座椅'),('机甲赛车','機甲'),('骑宠','騎寵'),('宠物','寵物'),('车灵','車靈'),('A车','賽車'),('B车','賽車'),('C车','賽車'),('T车','機甲'),('赛车','賽車')]
SUFFIX=sorted([(v,k) for k,v in CATS.items() if k not in ('其他','賽車','機甲','開場秀','服飾','姿勢','ECU')]+[('变色名称','變色名'),('场景名片夹','名片'),('场景名片','名片'),('名片夹','名片'),('气泡','發言氣泡'),('个性按键','按鍵'),('特殊pose','姿勢'),('套装','服飾'),('服饰','服飾'),('宝宝套装礼盒','寶寶服飾')],key=lambda x:-len(x[0]))
MEDIA={'i.17173cdn.com','patchwiki.biligame.com','mmbiz.qpic.cn','mmbiz.qlogo.cn','game.gtimg.cn','ossweb-img.qq.com','inews.gtimg.com','img1.ali213.net','fs.img4399.com','p.qpic.cn','img.4399.com','pic.kts.g.mi.com','i0.hdslb.com','i1.hdslb.com','i2.hdslb.com','i3.hdslb.com','newsimg.5054399.com','img.5054399.com'}
def wiki(s):return WIKI+u.quote(s,safe='')
def media_url(v):
 try:
  p=u.urlsplit(v);return p.scheme=='https' and (p.hostname in MEDIA or (p.hostname=='wiki.biligame.com' and u.unquote(p.path).startswith('/qqspeed/Special:Filepath/'))) and not p.username and not p.password and p.port in (None,443)
 except ValueError:return False

def classify(raw,default='其他'):
 s=str(raw).strip(); low=s.lower(); clean=re.sub(r'^开场\s*(?:show|秀|舞)\s*[·・:：\-]?\s*','',s,flags=re.I)
 if clean!=s:return ('開場秀','开场show·'+clean)
 for pre,cat in PREFIX:
  if low.startswith(pre.lower()) and len(s)>len(pre):return cat,s[len(pre):].strip(' ：·「」')
 for suf,cat in SUFFIX:
  if s.endswith(suf) and len(s)>len(suf):return cat,s[:-len(suf)].strip() if cat=='服飾' else s
 return ALIASES.get(default,default),s

def clean_caption(text):
 t=re.sub(r'^\s*[▲△▶▷【\s]+','',str(text)).strip('】 ')
 t=re.sub(r'\s*[（(](?:bgm|BGM).*?[）)]$','',t)
 t=re.sub(r'[-—·\s]*(?:效果展示|外观展示|外觀展示|动作展示|展示)(?:[-—\s]*[男女])?$','',t)
 t=re.sub(r'[-—\s]+[男女]$','',t).strip(' 「」“”')
 if not 2<=len(t)<=35 or re.search(r'返场|首发|上新|限时|活动|概率|技能|特性|温馨|奖励|点击|图片|全部|左右|获取|车手|\d月|^No\.|^\{',t,re.I) or PC.search(t):return None
 c,n=classify(t)
 if c=='其他' or len(n)<2:return None
 return c,n

def key(cat,n):return norm(cat)+':'+norm(n)
def add(store,cat,n,source,media=None,**kw):
 if cat not in CATS or not 2<=len(n)<=80 or PC.search(n) or not source.startswith('https://'):return None
 k=key(cat,n);r=store.setdefault(k,dict(id='dex-'+ident(k),name=n,cat=cat,sources=[],media=[],aliases=[]))
 if source not in r['sources']:r['sources'].append(source)
 if media and media_url(media) and not any(x['url']==media for x in r['media']):r['media'].append(dict(url=media,source=source,kind='動圖' if u.urlsplit(media).path.lower().endswith('.gif') or '/mmbiz_gif/' in media else '圖片'))
 for a,b in kw.items():
  if b not in (None,'',[]) and not r.get(a):r[a]=b
 return r

def merge_dex(old,new):
 out={}
 for r in old+new:
  if not r.get('sources'):continue
  for src in r['sources']:
   rr=add(out,r['cat'],r['name'],src,**{k:v for k,v in r.items() if k not in ('id','name','cat','sources','media','aliases','videos')})
   if rr:
    rr['aliases']=list(dict.fromkeys(rr['aliases']+r.get('aliases',[])))
    if r.get('videos'):
     rr['videos']=list({v['url']:v for v in rr.get('videos',[])+r['videos'] if isinstance(v,dict) and isinstance(v.get('url'),str)}.values())
    for m in r.get('media',[]):
     if media_url(m['url']) and not any(x['url']==m['url'] for x in rr['media']):rr['media'].append(m)
 return list(out.values())

def body_of(soup):return soup.select_one('#articleContent,.article-content,.gb-final-mod-article,.article-body,.article_content,.post-content,article,#mw-content-text,main') or soup

def image_of(im,url):
 for attr in ('data-original','data-src','data-url','data-lazy-src','src'):
  v=u.urljoin(url,im.get(attr) or '')
  if media_url(v):return v
 return ''

def article_items(raw,url):
 soup=BeautifulSoup(raw,'html.parser'); title=soup.find('h1'); title=title.get_text(' ',strip=True) if title else ''
 if not title or PC.search(title):return []
 body=body_of(soup); whole=' '.join(soup.stripped_strings);pos=whole.find(title);lead=whole[max(0,pos):max(0,pos)+800]
 if not (MOBILE.search(title+' '+lead) or '/z/qqfcsy/' in url):return []
 for x in body(['script','style','noscript','nav','footer','aside']):x.decompose()
 result={}; blocks=body.find_all(['p','h2','h3','h4','figure','figcaption'])
 # A caption after an image (or an explicit alt) is stronger evidence than a generic article hero.
 for im in body.find_all('img'):
  v=image_of(im,url)
  if not v:continue
  candidates=[im.get('alt',''),im.get('title','')];par=im.find_parent(['p','figure']) or im.parent
  if par:
   cap=par.find('figcaption')
   if cap:candidates.append(cap.get_text(' ',strip=True))
   nxt=par.find_next_sibling()
   if nxt and not nxt.find('img') and nxt.name in ('p','figcaption','div'):candidates.append(nxt.get_text(' ',strip=True))
  for t in candidates:
   pair=clean_caption(t)
   if pair:add(result,*pair,url,v);break
 # Explicitly named opening shows in body, including ones with video not exposed as img.
 for m in re.finditer(r'开场\s*(?:show|秀)\s*[·・：:]\s*([\u3400-\u9fff]{2,8}?)(?=首发|返场|上架|效果|道具|限时|[、，。！~（(\s]|$)',body.get_text(' ',strip=True),re.I):
  add(result,'開場秀','开场show·'+m[1],url)
 return list(result.values())

def wiki_items(raw,url,cat):
 soup=BeautifulSoup(raw,'html.parser'); body=soup.select_one('#mw-content-text .mw-parser-output,#mw-content-text')
 if not body:return []
 result={}
 for a in body.select('a[href]'):
  href=u.urljoin(url,a['href']);p=u.urlsplit(href);t=a.get_text(' ',strip=True)
  if p.hostname!='wiki.biligame.com' or not p.path.startswith('/qqspeed/') or p.query or p.fragment:continue
  title=u.unquote(p.path.rsplit('/',1)[-1]);
  if title!=t or not 2<=len(t)<=28 or re.search(r'图鉴|圖鑑|分类|分類|模板|帮助|文件|首页|攻略|数据表|排行榜|技能表|规则|说明|编辑|讨论|返回|[:：{}]',t):continue
  if re.search(r'载具|A级赛车|联赛车|勋章车|钻石车|道具宠物|竞速宠物|图鉴|查看更多',t):continue
  im=a.find('img');v=image_of(im,url) if im else ''
  # Only entries inside actual list/card content, not general navigation links.
  if not (a.find_parent(['li','td']) or a.find_parent(class_=re.compile('card|item|grid|dpl',re.I)) or a.find_parent(class_=re.compile('tabber|tab-content',re.I))):continue
  add(result,cat,t,href,v,indexSource=url)
 return list(result.values())

SEEDS=['https://news.17173.com/content/03042025/141502291.shtml','https://news.17173.com/content/09102025/170305244.shtml','https://news.17173.com/content/01202026/092330359.shtml','https://news.17173.com/content/09082026/111618486.shtml','https://news.17173.com/content/01132026/152753481.shtml','https://news.17173.com/z/qqfcsy/content/01132020/232353074.shtml','https://news.17173.com/z/qqfcsy/content/12102021/154158181.shtml','https://news.17173.com/content/05052025/153304548.shtml','https://news.17173.com/content/05102025/173004708.shtml','https://news.17173.com/content/02082025/203027210.shtml','https://news.17173.com/content/03172026/093545571.shtml','https://news.17173.com/content/12302025/091414993.shtml','https://game.xiaomi.com/viewpoint/1359077112_1775531601149_149','https://game.xiaomi.com/viewpoint/1359077112_1783390023463_149','https://game.xiaomi.com/viewpoint/1359077112_1788837500961_149']

def run(data):
 from crossweb import search,valid_url
 now=stamp();visited=data.setdefault('dexVisited',{});items=data.get('itemDex',[]); jobs=[]
 for cat,page in INDEXES.items():
  url=wiki(page)
  if visited.get(url,'')[:10]!=now[:10]:jobs.append((url,cat))
 urls=SEEDS+[x.get('url','') for x in data['sources'].values()]+[x.get('url','') for x in data.get('news',[])]
 # Every run explores different cosmetic/equipment types, not just generic return announcements.
 from datetime import datetime
 slot=int(datetime.fromisoformat(now).timestamp())//7200; categories=list(CATS.values()); terms=[categories[(slot+i)%len(categories)] for i in range(4)]+['开场show']
 def lookup(term):
  try:return search('Bing',f'QQ飞车手游 {term} 首发 返场 -端游 -电脑版')[:10]
  except Exception:return []
 with ThreadPoolExecutor(max_workers=5) as p:
  for result in p.map(lookup,terms):urls+=result
 for url in dict.fromkeys(urls):
  if valid_url(url) and u.urlsplit(url).hostname in ('news.17173.com','game.xiaomi.com','news.4399.com','bbs.4399.cn','m.ali213.net','www.ali213.net','speedm.qq.com','fcsy.qq.com','news.qq.com','pd.qq.com') and visited.get(url,'')[:10]!=now[:10]:jobs.append((url,''))
 jobs=jobs[:28]
 def work(job):
  url,cat=job
  try:
   raw=fetch(url);r=wiki_items(raw,url,cat) if cat else article_items(raw,url);return url,r,bool(r)
  except Exception:return url,[],False
 good=0;found=[]
 with ThreadPoolExecutor(max_workers=7) as p:
  for url,r,ok in p.map(work,jobs):
   if ok:visited[url]=now;good+=1;found+=r
 merged=merge_dex(items,found)
 from enrich import check_image
 checks=data.setdefault('dexMediaChecks',{});attempts=data.setdefault('dexMediaAttempts',{})
 # Repair a broken link and search named items even if the event index has never seen them.
 todo=[r for r in merged if not any(checks.get(m['url'],{}).get('state')!='broken' for m in r['media']) and attempts.get(r['id'],'')[:10]!=now[:10]]
 todo.sort(key=lambda r:(r['cat']!='開場秀',attempts.get(r['id'],''),r['name']))
 def repair(r):
  links=list(r['sources'])
  try:links+=search('Bing','QQ飞车手游 '+r['name']+' '+CATS[r['cat']]+' 外观 -端游 -电脑版')[:5]
  except Exception:pass
  for url in list(dict.fromkeys(links))[:4]:
   if not valid_url(url):continue
   try:
    raw=fetch(url);candidates=article_items(raw,url)
    for x in candidates:
     if key(x['cat'],x['name'])==key(r['cat'],r['name']) and x['media']:return r,x['media']
    if url.startswith(WIKI):
     soup=BeautifulSoup(raw,'html.parser');h=soup.select_one('#firstHeading,h1');body=soup.select_one('#mw-content-text')
     if h and body and norm(h.get_text(' ',strip=True))==norm(r['name']):
      for im in body.select('img'):
       alt=im.get('alt','');v=image_of(im,url)
       if v and norm(alt.rsplit('.',1)[0])==norm(r['name']):return r,[{'url':v,'source':url,'kind':'圖片'}]
   except Exception:continue
  return r,[]
 with ThreadPoolExecutor(max_workers=6) as pool:
  for r,media in pool.map(repair,todo[:16]):
   attempts[r['id']]=now
   for m in media:
    if not any(x['url']==m['url'] for x in r['media']):r['media'].append(m)
 candidates=sorted({m['url'] for r in merged for m in r['media']},key=lambda v:checks.get(v,{}).get('at',''))[:40]
 with ThreadPoolExecutor(max_workers=8) as pool:
  for v,state in zip(candidates,pool.map(check_image,candidates)):checks[v]={'state':state,'at':now}
 propagate(data,merged)
 data['itemDex']=merged;data['dexVisited']=dict(sorted(visited.items(),key=lambda p:p[1])[-4000:]);data['dexCategories']=list(CATS)
 return {'ok':good>0,'count':len(data['itemDex'])-len(items),'attempted':len(jobs),'parsed':good,'total':len(data['itemDex'])}


def propagate(data,records):
 from organize import name,build
 records_by={key(r['cat'],r['name']):r for r in records}
 checks=data.get('dexMediaChecks',{})
 for e in data['events']:
  if e.get('image') and e.get('imageHealth')!='broken':continue
  cat,n=classify(name(e),e['cat']);r=records_by.get(key(cat,n)) or records_by.get(key(cat,name(e)))
  if not r:continue
  m=next((m for m in r['media'] if checks.get(m['url'],{}).get('state')!='broken'),None)
  if not m:continue
  src='deximg-'+ident(m['source']);data['sources'][src]={'name':'圖鑑外觀來源','url':m['source'],'level':'原文圖片','date':''}
  e.update(image=m['url'],imageSource=src,imageNote='同名同類物品外觀參考，非必然為本期活動海報',imageHealth=checks.get(m['url'],{}).get('state','unverified'))
 build(data)
