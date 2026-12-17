"""Bounded queue. Human review for prices, pity and player reports."""
from v9 import *
from crossweb import search,valid_url
from enrich import find_image
from update import MOBILE
from datetime import datetime,timedelta
def run():
 q=read(Path('queue.json'),{})
 state=read(Path('repair.json'),{'seen':{},'evidence':{},'images':{},'runs':[]})
 items={r['i']:r for r in read(S/'search.json',[])}
 due=[(i,k) for i,ks in q.items() for k in ks if i in items]
 today=stamp();cut=(datetime.fromisoformat(today)-timedelta(days=7)).isoformat()
 due=[x for x in due if state['seen'].get('/'.join(x),'')<cut]
 due.sort(key=lambda x:(state['seen'].get('/'.join(x),''),not items[x[0]]['h'],x[1]!='破圖',x[1]!='圖片'))
 report={'at':today,'tried':0,'parsed':0,'images':0,'failed':0}
 for i,k in due[:6]:
  task=i+'/'+k;n=items[i]['n'];state['seen'][task]=today;report['tried']+=1
  terms={'歷史':'返场 时间','動態展示':'实机 展示 GIF','圖片':'外观 展示','破圖':'外观 展示','保底':'最多 消耗 必得'}
  try:
   time.sleep(1);urls=search('Bing','QQ飞车手游 "'+n+'" '+terms[k]+' -端游 -台服')
  except Exception:urls=[]
  success=False
  for u in [v for v in urls if valid_url(v) and url.urlsplit(v).hostname in {'news.17173.com','game.xiaomi.com','news.4399.com','fcsy.qq.com','news.qq.com','m.ali213.net'}][:2]:
   try:
    time.sleep(1);raw=fetch(u);b=BS(raw,'html.parser')
    lead=b.get_text(' ',strip=True)
    if PC.search(lead[:300]) or not MOBILE.search(lead[:700]) or n not in lead:continue
    if k in ('圖片','破圖','動態展示'):
     im=find_image(raw,u,n)
     if not im or not media_url(im) or k=='動態展示' and '.gif' not in im:continue
     if im in items[i]['p']:continue
     state['images'][i]=[im,u];report['images']+=1
    elif not re.search('返场' if k=='歷史' else '最多|必得|保底',lead):continue
    state['evidence'][task]=u;report['parsed']+=1;success=True;break
   except Exception:continue
  if not success:report['failed']+=1
 state['runs']=([report]+state['runs'])[:60];save(Path('repair.json'),state);print(report)
if __name__=='__main__':run()
