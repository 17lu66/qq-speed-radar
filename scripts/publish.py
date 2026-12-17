from v9 import *
from collections import Counter
import io
from PIL import Image,ImageStat
def caption(raw,u):
 b=BS(raw,'html.parser')
 if 'QQ飞车手游' not in b.get_text() or PC.search(b.title.get_text() if b.title else ''):return 0
 result=[]
 for a in b.find_all(string=re.compile('^\\s*▲')):
  t=re.sub('（.*|(?:外观|效果|动作)?展示$','',a.strip()[1:])
  if not 2<len(t)<23 or re.search('展示|查看|左右|返场|抽奖|上新|奖励|说明|预览|礼包|[，。]',t):continue
  im=a.find_previous('img');prev=a.find_previous(string=lambda v:v and v.strip())
  pic=''
  if im and prev==im.find_previous(string=lambda v:v and v.strip()):
   pic=url.urljoin(u,im.get('data-src') or im.get('data-original') or im.get('src') or (im.get('srcset','')+' ').split(' ')[0])
   if not (media_url(pic) and 'i.17173cdn.com/' in pic and re.search(r'\.(gif|png|jpe?g)',pic)):pic=''
  cat=None;n=t;tag=''
  for p,c in [('双人座椅','座椅'),('单人座椅','座椅'),('魔法套装','服飾'),('幻生套装','服飾'),('宠物皮肤','寵物皮膚'),('骑宠皮肤','騎寵皮膚'),('机甲皮肤','機甲皮膚'),('赛车皮肤','賽車皮膚')]:
   if t.startswith(p):cat=c;n=t[len(p):];tag=p;break
  if not cat:
   for p,c in [('宝宝套装','寶寶服飾'),('动作套装','服飾'),('套装','服飾'),('服饰','服飾'),('名片动作','名片動作'),('发言气泡','發言氣泡'),('气泡','發言氣泡'),('变色名称','變色名'),('变色名','變色名'),('美甲','美甲'),('纹身','紋身'),('翅膀','翅膀'),('手持','手持'),('手链','手鏈'),('戒指','戒指'),('头饰','頭飾'),('背饰','背飾'),('头像框','頭像框'),('飞饰','飛飾'),('全身特效','特效'),('个性按键','按鍵'),('车轮','車輪'),('大喷','大噴'),('称号','稱號'),('名片夹','名片'),('名片','名片'),('情侣动作','動作'),('房间徽章','徽章')]:
    if t.endswith(p):cat=c;n=t[:-len(p)] if c=='服飾' else t;tag=p;break
  if t.lower().startswith('开场show·'):cat='開場秀'
  if cat and len(n)>=2 and not PC.search(n) and not re.search('^(?:全新|获得|专属|男|女|套装|动作|多款|[0-9]+月)',n):result.append([cat,n,pic,tag])
 if result:master.setdefault('captions',{})[u]=result
 return len(result)
def articles():
 urls=sorted(set(x['url'] for x in list(D['sources'].values())+D['news'] if x['url'].startswith('https://news.17173.com/')))
 if cache:
  for u in urls:
   p=Path(cache).parent/'articles'/hashlib.md5(u.encode()).hexdigest()
   if p.exists():caption(p.read_bytes(),u)
  for x in D['itemDex']:
   if x['cat']=='開場秀':
    p=Path(cache)/x['name'].split('·')[-1]
    if p.exists() and x['sources'][0] in urls:caption(p.read_bytes(),x['sources'][0])
 else:
  pending=[u for u in urls if u not in master.get('captions',{})]
  if pending:
   j=master.get('articleCursor',0)%len(pending)
   for u in (pending[j:]+pending[:j])[:4]:
    time.sleep(1);source(ident(u),u,caption)
   master['articleCursor']=j+4
 save(P,master)
def publish():
 build()
 for u,rows in master.get('captions',{}).items():
  for c,n,p,t in rows:
   if "&" in n:continue
   if n=="天线宝宝套装":c="服飾";n="天线宝宝"
   for nm in re.split('[／/]',n):put(c,nm,u,p if nm==n else '',tag=t)
 u='https://fcsy.qq.com/webplat/info/news_version3/28528/28529/28531/m19689/202612/994334.shtml'
 for c,v in {'戒指':'蓝泪星冕戒指 鸣剑·曳影戒指 墨色星辞戒指','髮型':'蓝泪星冕发饰 银灰夜章发饰 灵狐粉韵发饰 墨色星辞发饰','服飾':'蓝泪星冕 绝冕浮庭 灵狐粉韵 墨色星辞','背飾':'蓝泪星冕背饰 银灰夜章背饰 青丘·九尾背饰 灵狐粉韵背饰 墨色星辞背饰','手持':'蓝泪星冕手饰 银灰夜章手持 青丘·九尾手持 鸣剑·曳影手持 灵狐粉韵手持 墨色星辞手持','耳飾':'蓝泪星冕耳饰','面飾':'蓝泪星冕面饰','上衣':'银灰夜章上装','下裝':'银灰夜章下装','鞋子':'银灰夜章鞋','名片動作':'仰望星河名片动作','寵物皮膚':'千面雾使 花伶'.replace(' ','_')}.items():
  for n in v.split():put(c,n.replace('_',' '),u,tag='245期')
 for a in read(Path('review.json'),[]):
  if a.get('approved') is True and a.get('scope')=='cn-mobile':put(a['cat'],a['name'],a['source'],a.get('image',''),info=a.get('note'))
 put('服飾','雪色幻想','https://news.17173.com/content/12022026/174224160.shtml','https://i.17173cdn.com/2fhnvk/YWxqaGBf/cms3/IvTnQUbuiBcemxg.jpg')
 for n,pics in {'鸣剑·曳影': ['https://fs.img4399.com/bbs/202412/3/2024004679886/unPIXVLZYx.962x699.gif', 'https://fs.img4399.com/bbs/202412/3/2024004679884/eUL6bOmQz8.962x699.gif', 'https://fs.img4399.com/bbs/202412/3/2024004679885/1iQkfyW2HE.962x699.gif'], '青丘·九尾': ['https://fs.img4399.com/bbs/202412/3/2024004679889/C29uBv5ZyS.962x699.gif', 'https://fs.img4399.com/bbs/202412/3/2024004679887/K4aWox8wBs.528x349.gif', 'https://fs.img4399.com/bbs/202412/3/2024004679888/2mCceDj1ug.528x349.gif']}.items():
  for pic in pics:put('服飾',n,'https://bbs.4399.cn/thread-view-tid-47255844',pic)
 repair=read(Path('repair.json'),{})
 for r in list(db.values()):
  if r['id'] in repair.get('images',{}):
   im,ref=repair['images'][r['id']];put(r['cat'],r['name'],ref,im)
 for n,traits in read(Path('traits.json'),{}).items():
  if '賽車' in by.get(key(n),{}):by[key(n)]['賽車']['traits']=traits
 for r in db.values():
  for im in list(r['images']):
   if '!' in im and '17173cdn' in im and im.split('!')[0] not in r['images']:r['images'].append(im.split('!')[0])
  r['images'].sort(key=lambda im:not master.get('checks',{}).get(im,[True])[0])
 events={x['id']:x for x in D['events']}
 items=list(db.values())
 assert len(items)>1200 and len({r['id'] for r in items})==len(items)
 prior=read(S/'status.json',{});now=stamp()
 parts={};counts=Counter();queue={};nperiod=0;conflicts=0
 for r in items:
  r.setdefault('tw',tw.convert(r['name']))
  k=r['id'];periods={}
  for i in r['history']:
   e=events[i];date.fromisoformat(e['start'])
   if e.get('end'):assert date.fromisoformat(e['end'])>=date.fromisoformat(e['start'])
   periods.setdefault(e['start'],[]).append(i)
  r['history']=list(dict(sorted(periods.items(),reverse=True)).values())
  nperiod+=len(periods)
  conflicts+=sum(any(len({str(events[i][f]) for i in ids if events[i].get(f)})>1 for f in ['price','mode','end','pity']) for ids in periods.values())
  counts[r['cat']]+=1
  missing=[]
  if not r['images']:missing.append('圖片')
  if not periods:missing.append('歷史')
  if r['cat'] in ['機甲','開場秀','動作','座椅','特效'] and not any('.gif' in x for x in r['images']):missing.append('動態展示')
  if r.get('mode') and not any(events[i].get('pity') for ids in r['history'] for i in ids):missing.append('保底')
  if missing:queue[k]=missing
  parts.setdefault(k[1],{})[k]=r
 if '--check' in sys.argv:
  urls=list(dict.fromkeys(r['images'][0] for r in items if r['images']))
  j=master.get('checkCursor',0)%len(urls)
  for u in (urls[j:]+urls[:j])[:12]:
   time.sleep(.65)
   try:
    img=Image.open(io.BytesIO(fetch(u)));assert 32<min(img.size) and max(img.size)<8000
    img.thumbnail((96,96));assert max(ImageStat.Stat(img.convert('RGB')).stddev)>3
    ok=True
   except Exception:ok=False
   master.setdefault('checks',{})[u]=[ok,now]
  master['checkCursor']=j+12;save(P,master)
 for r in items:
  if r['images'] and not master.get('checks',{}).get(r['images'][0],[True])[0]:queue.setdefault(r['id'],[]).append('破圖')
 save(Path('queue.json'),queue)
 refs={}
 for h,chunk in parts.items():
  path='part-'+h+'.json';refs[h]=ident(json.dumps(chunk));save(S/path,chunk)
 search=[dict(i=r['id'],n=r['name'],t=r['tw'],c=r['cat'],a=r['aliases'],g=r.get('grade',''),p=r.get('images',[None])[:1],h=r['history'],m=r.get('mode',''),x=r.get('tag',''),f=r.get('factory','')) for r in items]
 news=[dict(title=n,url=h,level='騰訊官網',date='') for h,n in master.get('official',{}).items()]
 news+=sorted([n for n in D['news'] if not PC.search(n['title']) and 'speed.qq.com/' not in n['url']],key=lambda n:n.get('date') or '',reverse=True)
 core=dict(version=9,updated=D['updated'],events=events,sources=D['sources'],benefits=D['benefits'],rules=D['rules'],news=list({n['url']:n for n in news}.values()),refs=refs)
 save(S/'core.json',core);save(S/'search.json',search)
 metrics=dict(items=len(items),photos=sum(bool(r['images']) for r in items),periods=nperiod,pity=sum(bool(e.get('pity')) for e in events.values()),gif=sum(any('.gif' in u for u in r['images']) for r in items),skills=len(master.get('skills',{})))
 success=any(log.get(k,{}).get('ok') for k in ('cardb','petdb','mapdb'))
 delta={k:v-prior.get('metrics',{}).get(k,v) for k,v in metrics.items()}
 status=dict(repairs=repair.get('runs',[])[:6],candidates=repair.get('evidence',{}),metrics=metrics,counts=counts,queue=Counter(t for ts in queue.values() for t in ts),conflicts=conflicts,checked=now,success=now if success else prior.get('success'),sources=log,legacy=D['sync'],runs=([dict(time=now,delta=delta,failed=sum(not x['ok'] for x in log.values()),baseline=not prior)]+prior.get('runs',[]))[:60])
 save(S/'status.json',status);print(metrics,status['queue'],log)
if __name__=='__main__':
 if '--refresh' in sys.argv:refresh();articles()
 publish()
