import json,pathlib,collections
from datetime import date
def load(n):return json.loads((pathlib.Path('site')/(n+'.json')).read_text())
s=load('search');d=load('core');stats=load('status')
assert d['version']==9 and stats['metrics']['items']==len(s)>=1650
assert load('data')['platform']=='cn-mobile'
assert len({i['i'] for i in s})==len(s)
parts={k:load('part-'+k) for k in d['refs']}
for r in s:
 x=parts[r['i'][1]][r['i']]
 assert x['name']==r['n'] and x['cat']==r['c'] and x['sources']
 assert all(u.startswith('https://') and '://speed.qq.com/' not in u for u in x['sources']+x['images'])
 assert all(j in d['events'] for g in r['h'] for j in g)
 assert len({d['events'][g[0]]['start'] for g in r['h']})==len(r['h'])
assert sum(r['c']=='開場秀' for r in s)>=6
assert sum(r['c']=='賽車' for r in s)>=450
assert any(r['n']=='云旌' and r['c']=='機甲' for r in s)
assert any(r['n']=='云旌 吕布' and r['c']=='機甲皮膚' for r in s)
assert all(x['source'] in d['sources'] for x in d['events'].values())
assert all(x.get('pity') is None or x['pity']>0 for x in d['events'].values())
print('V9 validated',stats['metrics'])
