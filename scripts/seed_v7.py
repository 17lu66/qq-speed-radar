import json
from pathlib import Path
from itemdex import add,merge_dex,wiki,CATS,SEEDS,classify,key
from update import ident
from organize import build
p=Path('site/data.json');d=json.loads(p.read_text());r={}
# Known names from published mobile catalogues (not necessarily complete).
car='S-霆光 S-幻星 S-月影 S-流火 S-时序使者 S-冰魄 S-星煌 S-天行者 S-裁决者 S-逐星者 S-擎天雷诺 L-耀光神谕 L-狼影 L-清 L-白狼 L-战耀双生 夜宴 天外之星 奇奇国王 罗小黑 酷喵雷诺 龙腾狮舞 星河蝶舞 幽蓝蔷薇 霹雳针尖 童谣序曲 神圣天使兽 时之夭 永耀纪元 盛夏甜心 重甲神兵 星空猎手 圣光雪狐 噬火 阿斯拉达AKF-0 缤纷神驹 日曜 幻影战神 沧海 赤韵流音 圣金狮王 烬蛇 幻金龙影 玄月 炎君 沧瑞 星海幻翼 御炎神兵 裂地玄甲 奔雷圣卫 神风玉堂 天蓬 狱火啸天 星渚·星烨 龙行墨韵 邮政天启 粉喵雷诺 童绘森屿·辉熠 愚乐制造机 飞天仙阁 穹梦韶宇·晨曜 灰太狼大王 星黛迷梦·浮隅'.split()
for n in car:add(r,'賽車',n,wiki('赛车图鉴'),indexSource=wiki('赛车图鉴'))
for n in '天启 暗刃 黑金 蓝影主宰 荣耀之光 白玉神驹 黑夜传说 时空之翼 极地战甲 S-破晓者 S-烈魂者 黑耀闪电 圣光雪狐 极光 燃魂针尖 火神 骑士精神 幻影战神 魅影王爵 天蓬 极音战歌 迅捷流星 晶耀之星 S-追光者 动感熊猫 沧海 赤橙梦魇 亚洲荣耀 海神 风暴剃刀 星舞者 双生战神 圣金狮王 冰皇 火线追击 S-擎天雷诺 沙漠领主 惊鸿 地狱天启 月光女神 星空猎手 苍穹绝影 金刃黄蜂'.split():add(r,'賽車',n,'https://news.17173.com/z/qqfcsy/content/03162020/194710338.shtml')
for n in '卷卷达人 趣多多 堆堆 嗷呜 打工魂 考拉 小白象'.split():add(r,'寵物',n,wiki(n))
# Actual opening-show releases, with known availability; no assumed expiry for rank shop.
A,B,C,D,E=SEEDS[:5]; F='https://game.xiaomi.com/viewpoint/1359077112_1775531601149_149';G='https://game.xiaomi.com/viewpoint/1359077112_1783390023463_149'; H='https://www.sina.cn/news/detail/5317827904936275.html'
base='https://i.17173cdn.com/2fhnvk/YWxqaGBf/cms3/'
def evt(cat,n,src,start,end,kind='首發',mode='許願池',price=30,unit='許願金幣',img=None,notes='當期公開活動；指定物品保底尚未核實。'):
 rr=add(r,cat,n,src,img,mode=mode); sid='v7src-'+ident(src);d['sources'][sid]=dict(name='手遊原文・'+n,url=src,level='媒體轉述',date='');e=dict(id='v7-'+ident(n+'|'+start),name=n,cat=cat,mode=mode,kind=kind,start=start,end=end,unit=unit,price=price,units=1 if price is not None and mode=='許願池' else None,pity=None,source=sid,notes=notes)
 if img:e.update(image=img,imageSource=sid,imageNote='原文具名圖片／動圖')
 if not any(x['id']==e['id'] for x in d['events']):d['events'].append(e)
 return rr
for n,src,st,en,img in [('极简',A,'2025-03-07','',None),('誓言',B,'2025-09-14','2025-09-27',None),('角璃',C,'2026-01-24','2026-02-28',base+'rEqHDubtpmpFwpn.gif'),('降临',F,'2026-04-12','2026-05-31',None),('萌趣',H,'2026-07-12','2026-08-24',None),('贺喜',D,'2026-09-13','2026-10-18',None)]:
 evt('開場秀','开场show·'+n,src,st,en,mode='排位商店' if n=='极简' else '許願池',price=None if n=='极简' else 30,unit='排位幣' if n=='极简' else '許願金幣',img=img,notes='排位幣兌換；未公布截止日期。' if n=='极简' else '該期獎池單價；指定物品保底未確認。')
evt('開場秀','开场show·誓言',E,'2026-01-14','2026-01-20','返場')
# Named co-rewards separated, preserving category and date.
for src,st,en,rows in [(B,'2025-09-14','2025-09-27',[('服飾','黑潮迷心',None),('個性皮膚','麦浪色',None),('紋身','星芒纹身',None),('發言氣泡','鹿影轻语发言气泡',None),('變色名','鹿影轻语变色名',None)]),(C,'2026-01-24','2026-02-28',[('服飾','星光甜心',base+'vFSEqmbtpmpFrzt.png'),('變色名','粉梦星尘变色名称',None),('發言氣泡','粉梦星尘发言气泡',None),('美甲','幻梦玫瑰美甲',None),('紋身','圣光纹身',None)]),(F,'2026-04-12','2026-05-31',[('服飾','暗区风潮',None),('變色名','绿蔓花语变色名称',None),('發言氣泡','绿蔓花语发言气泡',None),('美甲','烟紫罗曼美甲',None),('紋身','星蕊纹身',None),('表情','软眸轻讶表情',None)]),(D,'2026-09-13','2026-10-18',[('名片','鱼舞清澜场景名片',base+'iorduSbubFqimmd.png'),('發言氣泡','樱铃绵梦气泡',None),('服飾','浮光绿翡',base+'megkNUbubFqimwd.png'),('美甲','夏日花酿美甲',None)])]:
 for cat,n,img in rows:evt(cat,n,src,st,en,img=img)
evt('服飾','圣魔咏咒',C,'2026-01-23','2026-02-28',mode='星願寶盒',price=10,unit='星願水晶',img=base+'FRjpWRbtpmpFrAo.png')
evt('機甲','墨影青龙',C,'2026-01-23','2026-02-01','返場','機甲珍寶',30,'機甲源石',base+'UzOqnTbtpmpFsaq.png')
for n in ['月影 晶雪大喷','霆光 霜月大喷']:evt('大噴',n,C,'2026-01-21','2026-01-27','返場','新補給',30,'金晶能量')
for n in '冰魄 釉龙|冰魄 天使之羽|冰魄 德古拉|冰魄 冰晶|冰魄 樱寒|冰魄 紫金勇士|冰魄 灼焰|冰魄 麒麟|冰魄 RSG'.split('|'):add(r,'賽車皮膚',n,SEEDS[8])
for c,n in [('車靈','米拉'),('服飾','魔典祈新')]:add(r,c,n,SEEDS[11])
for n in ['幻星 絮语大喷','溯光 絮语大喷','霆光 絮语大喷','弦音 絮语大喷','月影 絮语大喷']:add(r,'大噴',n,SEEDS[10])
for n in ['幻星 春谧','溯光 春谧','霆光 春谧','弦音 春谧','月影 春谧']:add(r,'賽車皮膚',n,SEEDS[10])
add(r,'車輪','絮语车轮',SEEDS[10]);add(r,'特效','炫光·絮语',SEEDS[10]);add(r,'車輪','线条小狗车轮',G);add(r,'按鍵','线条小狗按键',G)
for n in ['钻石','绑定钻石','点券','金币']:add(r,'貨幣',n,wiki('游戏简介'))
for n in ['许愿金币','水晶球','机甲源石','橙光能源','星愿水晶','宠物能量','幻境能量','摘星币','金晶能量']:add(r,'道具',n,'https://www.eryou-wiki.com/qqfc/news.html')
for n,st in [('倾世灵狐','2020-01-11'),('恶魔甜心','2020-01-12'),('吟圣使者','2020-01-12')]:evt('服飾',n,SEEDS[5],st,'2020-01-17' if n=='倾世灵狐' else '','返場','活動',None,'')
evt('賽車','S-追光者','https://news.17173.com/z/qqfcsy/content/05262020/153926708.shtml','2020-05-29','2020-06-11','返場','工坊',None,'橙光能源')
evt('服飾','星之王冠','https://news.17173.com/z/qqfcsy/content/12022020/180556292.shtml','2020-12-05','2020-12-13','返場','魔法衣櫥',None,'水晶球')
# Visually verified source pictures, not search-engine guesses.
for cat,n,src,img in [('賽車','S-追光者',SEEDS[5],'umfBlDbnEphxtjx.jpg'),('賽車','海神',SEEDS[5],'jiIfgxbnEphxsBe.jpg'),('服飾','海之境',SEEDS[5],'segRKvbnEphxssk.jpg'),('服飾','倾世灵狐',SEEDS[5],'omIIPybnEphxnoD.jpg')]:add(r,cat,n,src,base+img)
add(r,'開場秀','开场show·降临',F,'https://pic.kts.g.mi.com/db1c57e3035e9c7a85ca3bbf396f05444429117732906705136.png')
evt('服飾','瓷梦甜裙',G,'2026-07-12','2026-08-24',img='https://pic.kts.g.mi.com/b188fe879ad9d4710412ad77fce3d0b05226125300801756047.jpg')
for n in ['落日潮汐场景名片夹','暖灯映雪场景名片夹']:evt('名片',n,G,'2026-07-12','2026-08-24')
for n in ['云旌 线条小狗','枢米尔 线条小狗','魅娅 线条小狗','溯光 线条小狗','冰魄 线条小狗','月影 线条小狗']:add(r,'賽車皮膚',n,G)
for cat,n in [('機甲','魅娅'),('賽車皮膚','魅娅 貂蝉'),('賽車皮膚','魅娅 世界之蛇'),('賽車皮膚','魅娅 天禄昭祥'),('姿勢','貂蝉特殊pose'),('車輪','貂蝉车轮'),('特殊場景','世界之蛇特殊场景'),('車輪','世界之蛇车轮')]:add(r,cat,n,D)
from itemdex import propagate
d['itemDex']=merge_dex(d.get('itemDex',[]),list(r.values()));d['dexCategories']=list(CATS);d['schemaVersion']=7;propagate(d,d['itemDex']);d['schemaVersion']=7;p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
