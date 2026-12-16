import json, sys
from pathlib import Path
p=Path('site/data.json'); new=json.loads(p.read_text()); oldp=Path(sys.argv[1])
if oldp.exists():
    old=json.loads(oldp.read_text()); existing={x['id']:x for x in new['events']}
    for e in old['events']:
        if e['id'] not in existing:existing[e['id']]=e
    new['events']=list(existing.values());new['sources']={**old['sources'],**new['sources']}
    for k in ['sync','lastActivitySync','news','historyVisited']:
        if k in old:new[k]=old[k]
    new['updated']=max(old['updated'],new['updated']);p.write_text(json.dumps(new,ensure_ascii=False,indent=2))
