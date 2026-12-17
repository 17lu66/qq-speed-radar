"""Conservative grouping; original evidence retained, no fuzzy substring merge."""
import re,unicodedata,hashlib
from datetime import date
# Explicit aliases only; variants, skins and multi-item announcements stay distinct.
ALIASES={
'S联赛A车S-霆光携皮肤返场':'S-霆光','A车S-霆光携皮肤返场':'S-霆光',
'传说级骑宠皮肤帝皇魂狮 赤火返场':'帝皇魂狮 赤火','T车「奥莉娜」携多款皮肤限时返场':'奥莉娜',
'机甲赛车云旌限时返场':'云旌','A车L-苍狼之耀限时返场':'L-苍狼之耀','魔法套装鸢尾迷情限时返场':'鸢尾迷情','魔法套装皓月霜华梦幻回归':'皓月霜华','动作套装羽落花嫁限时返场':'羽落花嫁','双人座椅虹之心限时返场':'虹之心','可幻化4人骑宠琼华仙驹返场':'琼华仙驹'}
TRANS=str.maketrans('飛車龍靈夢雲鳶鳴劍雙寵騎裝華霆穎聖獅風輕藍淚冕銀霜光韻紅戀圓樂終絕極場寶願璀璨','飞车龙灵梦云鸢鸣剑双宠骑装华霆颖圣狮风轻蓝泪冕银霜光韵红恋圆乐终绝极场宝愿璀璨')
def norm(s):return re.sub(r'[^\w]|_', '',unicodedata.normalize('NFKC',str(s)).translate(TRANS)).lower()
def name(e):
    n=e['name'].strip(); return ALIASES.get(n,n)
def key(e):return norm(name(e))
def rank(e):return (bool(e.get('verifiedDate')),bool(e.get('pity') is not None),bool(e.get('image')),bool(e.get('price') is not None),bool(e.get('end')),not e['id'].startswith(('auto-','histauto-')))
def build(data):
    groups={}
    for e in data['events']:
        k=key(e);g=groups.setdefault(k,{'id':k,'name':name(e),'cat':e['cat'],'eventIds':[],'periods':[],'images':[]})
        g['eventIds'].append(e['id'])
        if e.get('image') and e.get('imageHealth')!='broken' and not any(i['url']==e['image'] for i in g['images']):g['images'].append({'url':e['image'],'source':e.get('imageSource') or e['source'],'note':e.get('imageNote','來源外觀圖')})
    byid={e['id']:e for e in data['events']}
    for g in groups.values():
        dates={}
        for i in g['eventIds']:
            e=byid[i];dates.setdefault(e['start'],[]).append(e)
        for start,es in sorted(dates.items(),reverse=True):
            best=max(es,key=rank);conflicts={f:sorted({str(e[f]) for e in es if e.get(f) not in (None,'')}) for f in ('end','price','pity','mode')};conflicts={f:v for f,v in conflicts.items() if len(v)>1}
            g['periods'].append({'start':start,'end':best.get('end',''),'eventId':best['id'],'ids':[e['id'] for e in es],'conflicts':conflicts})
        g['cat']=max((byid[i] for i in g['eventIds']),key=rank)['cat']
    # Keep source evidence for explicit multi-item reports, but hide the redundant bundle card when both named items exist.
    for bundle,children in [('芳时予梦／璀璨星澜',['芳时予梦','璀璨星澜'])]:
        k=norm(bundle);cks=[norm(x) for x in children]
        if k in groups and all(c in groups for c in cks):
            parent=groups[k]
            if all(all(any(p['start']==bp['start'] for p in groups[c]['periods']) for bp in parent['periods']) for c in cks):
                for c in cks:
                    g=groups[c]
                    for bp in parent['periods']:
                        match=next(p for p in g['periods'] if p['start']==bp['start']);match['ids']=list(dict.fromkeys(match['ids']+bp['ids']));g['eventIds']=list(dict.fromkeys(g['eventIds']+bp['ids']))
                del groups[k]
    data['catalog']=sorted(groups.values(),key=lambda g:g['periods'][0]['start'],reverse=True)
    data['quality']={'raw':len(data['events']),'items':len(groups),'periods':sum(len(g['periods']) for g in groups.values()),'withImages':sum(bool(g['images']) for g in groups.values()),'missingImages':sum(not g['images'] for g in groups.values()),'conflicts':sum(bool(p['conflicts']) for g in groups.values() for p in g['periods'])}
    data['schemaVersion']=7
    return data
