"""Verify author metadata and the primary public post, excluding replies."""
import re,time,json,urllib.parse
from bs4 import BeautifulSoup
from update import fetch,stamp,MOBILE,PC,ident
from pathlib import Path
def verify(raw):
 b=BeautifulSoup(raw,'html.parser')
 text=b.get_text(' ',strip=True)
 m=re.search(r'佛系明珠\s+(\d\d-\d\d-\d\d)\s+\d\d:\d\d\s+微博认证：游戏博主',text[:500])
 if not m:return
 lead=text[m.end():].split('发布于')[0][:1000]
 if MOBILE.search(text[:m.start()]+' '+lead) and not PC.search(lead) and ('飞车' in lead or '机甲' in lead or '许愿池' in lead):return '20'+m[1]
def run():
 p=Path('site/data.json');d=json.loads(p.read_text());now=stamp()
 urls={n['url'] for n in d['news'] if '佛系明珠' in n['title']+n['level']}
 try:
  from crossweb import search
  urls.update(search('Bing','site:sina.cn/news/detail/ "佛系明珠" "QQ飞车手游"'))
 except Exception:pass
 seen=d.setdefault('sinaVerified',{});ok=tried=0
 for u in sorted(urls,key=lambda u:seen.get(u,{}).get('at','')):
  if not re.fullmatch(r'https://(?:www\.)?sina\.cn/news/detail/\d+\.html',u) or seen.get(u,{}).get('date'):continue
  if tried>=4:break
  tried+=1
  try:time.sleep(1);date=verify(fetch(u))
  except Exception:date=None
  seen[u]={'at':now,'date':date}
  if date:
   ok+=1;entry=next((n for n in d['news'] if n['url']==u),None)
   if entry:entry.update(level='佛系明珠 · 已核作者／玩家情報',date=date)
   else:d['news'].append(dict(id='sina-'+ident(u),title='佛系明珠 · 公開貼文',date=date,url=u,level='玩家情報'))
 d['sinaLast']={'checked':now,'attempted':tried,'verified':ok}
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
if __name__=='__main__':run()
