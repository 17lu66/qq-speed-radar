import re,json,sys,hashlib,os,time,collections,urllib.parse as url
from pathlib import Path
from bs4 import BeautifulSoup as BS
from opencc import OpenCC
from update import fetch,stamp,PC,ident
from itemdex import media_url,wiki
from datetime import date
S=Path('site'); P=S/'master.json'; D=json.loads((S/'data.json').read_text())
cc=OpenCC('t2s');tw=OpenCC('s2t')
def key(n):return re.sub(r'[^\w]','',cc.convert(n).lower())
def save(p,d):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')));t.replace(p)
def read(p,default):return json.loads(p.read_text()) if p.exists() else default
master=read(P,{}); log={}; db={}; by={}; cache=os.getenv('RADAR_RAW')
def source(n,u,fn):
 try:
  b=(Path(cache)/n).read_bytes() if cache else fetch(u)
  count=fn(b,u)
  if not count:raise ValueError('無有效資料')
  log[n]=dict(ok=True,rows=count)
 except Exception as e:log[n]=dict(ok=False,error=str(e)[:100])
def put(cat,n,src,img='',**kw):
 n=n.strip()
 if not n or (cat=='賽車' and n=='逐星者') or PC.search(n) or not src.startswith('https://'):return
 k=cat+'|'+key(n)
 r=db.setdefault(k,dict(id='r'+ident(k),name=n,cat=cat,sources=[],images=[],aliases=[],history=[]))
 by.setdefault(key(n),{})[cat]=r
 if src not in r['sources']:r['sources'].append(src)
 if img.startswith('//'):img='https:'+img
 if img and media_url(img) and img not in r['images']:r['images'].append(img)
 for a,v in kw.items():
  if v and a not in r:r[a]=v
 return r
def official(raw,u):
 typ=u.split('/')[-2].split('_')[0]
 cb={'car':('cars_data','scsy_ad','cm_4e','cid_d3'),'pet':('pets_data','cwsy_80','mc_77','id_be'),'map':('maps_data','dtsy_1f','dtm_88','dtid_87')}[typ]
 s=raw.decode('utf-8-sig').strip()
 obj=json.loads(s[s.index('{'):s.rindex('}')+1])
 assert s.startswith(cb[0]+'(') and cb[1] in obj
 rows=obj[cb[1]]
 assert len(rows)>={'car':650,'pet':200,'map':100}[typ] and len(rows)>=len(master.get(typ,[]))*.95
 out=[]
 for a in rows:
  n=a[cb[2]].strip();i=a[cb[3]].lower()
  assert re.fullmatch(r'[\w -]+',i) and 0<len(n)<70 and not PC.search(n)
  f=a.get('ccxgxx_48') or [{}]
  out.append([n,i,a.get('jb_43',''),a.get('slt_3c',''),a.get('tt_8a',''),f[0].get('ccmz_36',''),a.get('jytg_a3','')])
 master[typ]=out
 return len(out)
def honor(raw,u):
 b=BS(raw,'html.parser');out=[]
 for j,t in enumerate(b.select('.mw-parser-output table')[:4]):
  for tr in t.select('tr'):
   txt=tr.get_text(' ',strip=True);m=re.search(r'文件:([^: ]+)\.png',txt)
   if m and '未上架' not in txt:out.append(['稱號',m[1],txt[m.end():].replace('未知','').strip()])
   if j==3:
    match=re.search(r'拥有([\u4e00-\u9fff]{2,8}?)(?:套装|全套)',txt)
    if match and match[1]!='自定义':out.append(['服飾',match[1],''])
    seat=re.search('套装(.{2,7})座椅',txt)
    if seat:out.append(['座椅',seat[1],''])
 if len(out)>30:master['honor']=out;return len(out)
def old(raw,u):
 b=BS(raw,'html.parser');out=[]
 for a in b.select('li a[href]'):
  im=a.select_one('img');n=a.get_text(strip=True)
  if im and n and n in im.get('alt','') and '/qqfc/shizhuang/' in a['href']:
   out.append([n,url.urljoin(u,a['href']),url.urljoin(u,im.get('data-original') or im.get('src',''))])
 if out:master['cloth']=out;return len(out)
def feed(raw,u):
 b=BS(raw,'html.parser');out=[]
 for a in b.select('a[href]'):
  href=url.urljoin(u,a['href']);n=a.get_text(' ',strip=True)
  if url.urlparse(href).hostname=='fcsy.qq.com' and len(n)>8 and not PC.search(n) and re.search(r'/(?:20\d{4}/\d+\.shtml|\d{5,}\.html)',href):out.append([n,href])
 if out:
  hist=master.setdefault('official',{})
  for n,h in out:hist[h]=n
 return len(out)
def skill(raw,n):
 b=BS(raw,'html.parser')
 if n not in b.get_text():return
 v=[re.sub(r'^.{2,4}满级\s*-\s*','',p.get_text(strip=True)) for p in b.select('.pic_sub p') if '满级' in p.text]
 if n=='企鹅囡囡' and '空喷落地喷动力提升11%' in b.get_text() and not v:v=['比賽尾掛加速度提升 8%','空噴及落地噴動力提升 11%']
 if n=='涂鸦精灵' and '超越或被超越时，68%' in b.get_text() and len(v)==1:v=['尾掛加速度提升 12%','傳遞閃電或導彈時有 70% 機會提升小噴極速 4.5 km/h，持續 6 秒','超越或被超越時有 68% 機會持續 7 秒，集氣每秒增加 2.3%，基礎極速增加 3.5 km/h，小噴動力提升 8%']
 if len(v)==3 or n=='企鹅囡囡' and len(v)==2:master.setdefault('skills',{})[n]=v;return 1
def refresh():
 for t in ['car','map','pet']:source(t+'db','https://speedm.qq.com/zlkdatasys/data/'+t+'_list/list.json',official)
 source('荣誉称号',wiki('荣誉称号'),honor)
 source('cloth','https://news.4399.com/qqfc/shizhuang/',old)
 source('fc','https://fcsy.qq.com/webplat/info/news_version3/28528/28529/m19688/list_1.shtml',feed)
 for j,n in enumerate(['tracks','guide','petlist']):source(n,'https://fcsy.qq.com/gicp/news/594/2/'+str(17942+j)+'/1.html',feed)
 if not cache:
  seq=master.get('officialPage',2)
  for j in range(3):
   time.sleep(.8);source('page-'+str(17942+j)+'-'+str(seq),'https://fcsy.qq.com/gicp/news/594/2/'+str(17942+j)+'/'+str(seq)+'.html',feed)
  master['officialPage']=seq+1 if seq<99 and any(x['ok'] for k,x in log.items() if k.startswith('page-')) else 2
 pets=master['pet'];start=master.get('cursor',0)
 for j in range(len(pets) if cache else 6):
  n,i,*_=pets[(start+j)%len(pets)]
  if cache:
   p=Path(cache).parent/'pets'/i
   if p.exists():skill(p.read_bytes(),n)
  elif n not in master.get('skills',{}):
   time.sleep(1);source('pet-'+i,'https://fcsy.qq.com/zlkdatasys/data/pets/'+url.quote(i)+'.html',lambda raw,u:skill(raw,n))
 master['cursor']=(start+j+1)%len(pets)
 print(log)
 assert all(master.get(k) for k in ['pet','map','car'])
 save(P,master)
rides={e['name'] for e in D['events'] if e['cat']=='騎寵'}|{'帝皇魂狮','莲梦灵蛇','琉白仙鹿'}
def build():
 base={'序列未来':'序列未来LYR','源极之星':'源极之星EXA','神威泰坦':'神威泰坦 RE'}
 for n,i,g,*_ in master['car']:
  if ' ' not in n and '皮肤' not in n:base[re.sub('^[SL]-','',n)]=n
 for t in ['car','map','pet']:
  for n,i,g,p,large,factory,level in master[t]:
   src='https://fcsy.qq.com/zlkdatasys/data/'+t+'s/'+url.quote(i)+'.html'
   c='賽道' if t=='map' else ('騎寵' if n in rides else '寵物')
   parent=''
   if t=='car':
    c='機甲' if g=='T' else '摩托車' if g.startswith('M') else '滑板' if g.startswith('L') else '賽車'
    part=re.split('[ ·-]',re.sub('^[SL]-|^赛车皮肤-','',n).replace('皮肤',''))[0]
    if n in ['玛莎拉蒂MC20 Cielo','风达 FC3S','布加迪 DRAGON','帕加尼Huayra R EVO']:c='賽車'
    elif n.startswith(('玛莎拉蒂MC20 Cielo ','时序 ','阿斯顿马丁 ','布加迪 渊虹','曜影-','指挥官-','迈凯伦-','哈迪斯-','兰博基尼-','伊修扎克-')):c='賽車皮膚'
    elif n not in ['神威泰坦 RE','卡罗拉 锐放','探索者-X','SPEED-86'] and ('皮肤' in n or (' ' in n or '-' in re.sub('^[SL]-','',n) or n=='白玉神驹·金辉') and part in base):
     parent=base.get(part,part);c='機甲皮膚' if g=='T' else '賽車皮膚'
    elif ' ' in n and n not in ['神威泰坦 RE','卡罗拉 锐放']:c='載具待分類'
   r=put(c,n,src,p,grade=g,factory=factory,level=level,parent=parent,skill=master.get('skills',{}).get(n),official=i)
   if large:put(c,n,src,large)
   if n.startswith('S-') or n in base.values() and g=='T':
    r['aliases']+=[a for a,v in base.items() if v==n and a!=n]
 for c,n,info in master.get('honor',[]):put(c,n,wiki('荣誉称号'),info=info)
 for r in D['itemDex']:
  n=r['name'];c=r['cat']
  if c in ('賽車','機甲','賽車皮膚','寵物') and by.get(key(n)):
   if any(x.get('official') for x in by[key(n)].values()):continue
  if not r['sources'] or ('&' in n) or re.search(r'返场|限时|首发|上新|时间|[／/]|^\d+月',n):continue
  if c=='賽車' and n in ['玛莎拉蒂MC20','狱火啸天','穹梦韶宇·晨曜','熔岩王座·赤翼','日耀','电光游侠']:continue
  if c=='賽車皮膚' and n.split()[0] in ('魅娅','云旌','枢米尔'):c='機甲皮膚'
  for s in r['sources']:put(c,n,s,mode=r.get('mode'))
  for im in r.get('media',[]):put(c,n,r['sources'][0],im['url'])
 for n,s,p in master.get('cloth',[]):
  for c in list(by.get(key(n),{})):
   if c in '髮型 鞋子 表情 手持 服飾 上衣 下裝 翅膀'.split():put(c,n,s,p)
 for e in D['events']:
  n=e['name'].strip();n='S-逐星者' if n=='逐星者' else n;c=e['cat'];src=D['sources'].get(e['source'],{}).get('url','')
  if not src.startswith('https://') or 'speed.qq.com/' in src or PC.search(n) or n=='返场时间':continue
  if e['id'].startswith(('auto','histauto')):
   n=re.sub('^(?:0[1-9])?(?:传说级)?(?:自带背景)?(?:双人座椅|动作套装|魔法套装|机甲赛车|机甲皮肤|赛车皮肤|骑宠皮肤|骑宠|S联赛A车|A车)','',n)
   n=re.sub('(?:携多款皮肤|携皮肤)?(?:限时)?(?:返场|回归).*','',n)
   if e['id']=='histauto-a5e5e2dd3dbe7a1bd8' or key(n) not in by or n in ('冰晶独角兽','帝皇魂狮 赤火') and any(x['name']==n and x.get('end')==e.get('end') and x['start']!=e['start'] for x in D['events']):continue
  if c in ('其他','福利') or re.search('上新|返场|限时|首发|领取|时间',n):continue
  for nm in re.split('[／/]',n):
   nm=nm.strip();choices=by.get(key(nm),{});cat=c
   if nm.endswith('宝宝套装'):cat='寶寶服飾'
   if c=='皮膚':
    cat=next((x for x in choices if '皮膚' in x),None) or ('騎寵皮膚' if nm.startswith('帝皇魂狮') else '寵物皮膚' if nm.startswith(('九天神鸟','猩红玫瑰')) else '機甲皮膚' if nm.startswith(('序列未来','奥莉娜','云旌','云逍')) else '賽車皮膚')
   if nm.startswith('蓝泪星冕') or nm=='绝冕浮庭':cat='服飾'
   if c=='機甲' and '機甲皮膚' in choices:cat='機甲皮膚'
   if c=='寵物' and nm in rides:cat='騎寵'
   if c=='賽車' and '機甲' in choices:cat='機甲'
   if e['id'].startswith(('auto','histauto')) and len(choices)==1:cat=next(iter(choices))
   r=put(cat,nm,src,mode=e['mode'])
   if not r:continue
   if e.get('image') and nm==n and not e['id'].startswith(('auto','histauto')):put(cat,nm,src,e['image'])
   r['history'].append(e['id'])
 for r in db.values():
  r['tw']=tw.convert(r['name'])
  if r['cat']=='開場秀':r['aliases'].append(r['name'].replace('show','秀'))
if __name__=='__main__':
 if '--refresh' in sys.argv:refresh()
 build()
 print(log,collections.Counter(r['cat'] for r in db.values()))
 print([r['name'] for r in db.values() if r['cat']=='載具待分類'])
 save(S/'items.json',list(db.values()))
