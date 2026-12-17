import json
from pathlib import Path
from organize import build,norm
P=Path(__file__).resolve().parents[1]/'site/data.json'
d=json.loads(P.read_text()); base='https://i.17173cdn.com/2fhnvk/YWxqaGBf/cms3/'
old='https://news.17173.com/z/qqfcsy/content/01132020/232353074.shtml';new='https://news.17173.com/content/12012026/111125134.shtml'
d['sources'].update({'v6-2020':dict(name='17173・2020年人气A车与套装返场',url=old,level='媒體轉載',date='2020-01-13'),'v6-dec':dict(name='QQ飛車手遊官方署名・17173轉載',url=new,level='官方轉載',date='2026-12-01'),'v6-zx':dict(name='17173・逐星者玩家攻略',url='https://news.17173.com/z/qqfcsy/content/12272020/162121142_1.shtml',level='玩家實測',date='2020-12-27')})
rows=[
('S-追光者','賽車','2020-01-10','2020-01-16','工坊','返場','v6-2020','umfBlDbnEphxtjx.jpg','',None,None,None,'鑽石工坊'),
('海神','賽車','2020-01-10','2020-01-16','納米車間','返場','v6-2020','jiIfgxbnEphxsBe.jpg','充能晶體',None,None,None,'可用納米芯片兌換'),
('海之境','服飾','2020-01-10','2020-01-16','納米車間','返場','v6-2020','UgomyNbnEphxseE.gif','充能晶體',None,None,None,'男裝展示'),
('倾世灵狐','服飾','2020-01-11','','活動','返場','v6-2020','','',None,None,None,'截止日期未公布於此來源'),
('恶魔甜心／吟圣使者','服飾','2020-01-12','','活動','返場','v6-2020','xiIKxubnEphxnfe.jpg','',None,None,None,'原文同張男女套裝圖，截止未知'),
('逐星者','賽車','2020-12-22','2021-01-03','工坊','返場','v6-zx','','橙光能源',None,None,None,'玩家歷史估計200～350能源；不是保底'),
('芳时予梦','服飾','2026-12-04','2027-01-10','星願寶盒','首發','v6-dec','asjMjRbuixzlzrA.png','星願水晶',10,None,None,'與璀璨星瀾同活動'),
('璀璨星澜','服飾','2026-12-04','2027-01-10','星願寶盒','首發','v6-dec','qLlOojbuixzlAqi.png','星願水晶',10,None,None,'與芳時予夢同活動'),
('云旌','機甲','2026-12-06','2026-12-20','機甲珍寶','返場','v6-dec','WySHUmbuixzlzpi.png','機甲源石',30,None,None,''),
('云旌 金阙聚财','皮膚','2026-12-06','2026-12-20','萬象寶光','返場','v6-dec','YTFlfXbuixzlApD.png','機甲源石',30,None,None,''),
('云旌 吕布','皮膚','2026-12-06','2026-12-20','三國·驚鴻','返場','v6-dec','kwXtTabuixzlztE.png','機甲源石',30,None,None,''),
('L-苍狼之耀','賽車','2026-12-02','2026-12-08','工坊','返場','v6-dec','tyLXygbuixzlArr.png','橙光能源',30,None,None,''),
('鸢尾迷情','服飾','2026-12-06','2026-12-20','星月轉盤','返場','v6-dec','WeMHhgbuixzlzsk.png','水晶球',10,3,None,''),
('皓月霜华','服飾','2026-12-02','2026-12-08','魔法衣櫥','返場','v6-dec','YEbIftbuixzlzpw.png','水晶球',10,3,None,''),
('羽落花嫁','服飾','2026-12-06','2026-12-20','星願寶盒','返場','v6-dec','RaLyHvbuixzlzvs.png','星願水晶',10,None,None,''),
('虹之心','座椅','2026-12-02','2026-12-08','摘星閣','返場','v6-dec','pwpvbmbuixzlztc.png','摘星幣',10,3,None,''),
('帝皇魂狮 赤火','皮膚','2026-12-06','2026-12-20','商城直購','返場','v6-dec','RpTbtzbuixzlzpn.png','',None,None,None,'原價10000鑽石；當期直購6000鑽石，不是抽獎保底'),
('皓月霜华宝宝套装','服飾','2026-12-02','2026-12-08','商城直購','返場','v6-dec','','',None,None,None,'當期792鑽石；原價990鑽石'),
]
from hashlib import sha256
for n,c,s,e,m,k,src,img,u,p,units,pity,note in rows:
    row=dict(id='v6-'+sha256((n+s).encode()).hexdigest()[:14],name=n,cat=c,start=s,end=e,mode=m,kind=k,source=src,unit=u,price=p,units=units,pity=pity,notes=note,verifiedDate=True)
    if img:row.update(image=base+img,imageSource=src,imageNote='原文對應外觀圖')
    d['events']=[x for x in d['events'] if x['id']!=row['id']];d['events'].append(row)
    if img:
        for x in d['events']:
            if norm(x['name'])==norm(n) and not x.get('image'):x.update(image=base+img,imageSource=src,imageNote='同物品歷史外觀圖')
    if n=='帝皇魂狮 赤火':row['directDiamonds']=6000
    if n=='皓月霜华宝宝套装':row['directDiamonds']=792
    if n=='逐星者':row['observedUnits']=[200,350]
# keep video as leads rather than asserting dates from title
for id,title,url,dt in [('v6-week133','第133期 12/14～12/20上新返場盤點','https://www.douyin.com/video/7719239779897016201','2026-12-15'),('v6-fo','佛系明珠・12月返場預告','https://www.sina.cn/news/detail/5370922610463765.html',''),('v6-lin','琳崽LinaBell・手遊活動整理','https://www.sina.cn/media/6437266238','')]:
    d['news']=[x for x in d['news'] if x['id']!=id]+[dict(id=id,title=title,url=url,date=dt,level='玩家情報／原文核對')]
build(d);P.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
