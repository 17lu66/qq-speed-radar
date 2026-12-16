import json,sys
from pathlib import Path
from update import PC,hostname
p=Path('site/data.json');new=json.loads(p.read_text());oldp=Path(sys.argv[1]);old=json.loads(oldp.read_text()) if oldp.exists() else {}
new['sources']={**old.get('sources',{}),**new['sources']};existing={x['id']:x for x in new['events']}
for e in old.get('events',[]):
    src=new['sources'].get(e.get('source'),{});h=hostname(src.get('url',''))
    if h=='speed.qq.com' or PC.search(e.get('name','')+' '+e.get('notes','')+' '+src.get('name','')):continue
    existing.setdefault(e['id'],e)
new['events']=list(existing.values());new['news']=list({x['id']:x for x in old.get('news',[])+new.get('news',[]) if hostname(x.get('url',''))!='speed.qq.com' and not PC.search(x.get('title',''))}.values())
for k in ['sync','lastActivitySync','historyVisited','crossVisited','crossStats']:
    if k in old:new[k]=old[k]
new['updated']=max(old.get('updated',''),new['updated']);p.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
