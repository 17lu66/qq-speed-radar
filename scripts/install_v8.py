import json,sys
from pathlib import Path
from update import PC,hostname
from organize import build
from itemdex import merge_dex
p=Path('site/data.json');new=json.loads(p.read_text());oldp=Path(sys.argv[1]);old=json.loads(oldp.read_text()) if oldp.exists() else {}
new['sources']={**old.get('sources',{}),**new['sources']};items={x['id']:x for x in new['events']}
for e in old.get('events',[]):
    src=new['sources'].get(e.get('source'),{})
    if hostname(src.get('url',''))=='speed.qq.com' or PC.search(e.get('name','')+' '+src.get('name','')):continue
    if e['id'] in items:items[e['id']]={**e,**{k:v for k,v in items[e['id']].items() if v not in (None,'')}}
    else:items[e['id']]=e
new['events']=list(items.values());new['news']=list({x['id']:x for x in old.get('news',[])+new.get('news',[]) if hostname(x.get('url',''))!='speed.qq.com' and not PC.search(x.get('title',''))}.values())
for k in ['sync','lastActivitySync','historyVisited','crossVisited','crossStats','imageChecks','imageAttempts','changes','dexVisited','dexMediaChecks','dexMediaAttempts','bulkState','videoAttempts','wikiFileAttempts','archiveSweep']:
    if k in old:new[k]=old[k]
new['itemDex']=merge_dex(old.get('itemDex',[]),new.get('itemDex',[]))
new['updated']=max(old.get('updated',''),new['updated']);build(new);new['schemaVersion']=8;p.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
