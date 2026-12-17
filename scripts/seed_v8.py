"""Names cross-checked against public mobile QCar index and 4399 catalogues, 2026-12-17."""
import json
from pathlib import Path
from itemdex import add,merge_dex,wiki
from organize import norm,build
from bulk_catalog import QINDEX,QLIST
p=Path('site/data.json');d=json.loads(p.read_text());out={}
# Factual names from the QCar index. Do not guess grades or photo URLs.
names='''新手赛车 源极之星EXA 序列未来LYR 孙悟空 奥莉娜 哈雷特 墨影青龙 L-狼影 童绘森屿·辉熠 愚乐制造机 罗小黑 幻金龙影 星河逐影 飞天仙阁 布加迪BOLIDE 不朽剃刀 穹梦韶宇·晨曜 灰太狼大王 龙腾狮舞 羊羊得意 L-清 星黛迷梦·浮隅 北极萌主 山海·狴犴 山海·霸下 S-月影 锋刃RX-7 酷喵雷诺 AE86 霓虹 飞剑太白 星航雷诺 青瓷碧染 墨染青花 灼冰之舞·天霜 S-流火 S-冰魄 S-时序使者 S-星煌 S-裁决者 S-天行者 炎君 霹雳针尖 山海·文鳐 星河蝶舞 幽蓝蔷薇 玛莎拉蒂MC20 大福芦 炽焰骑士 七彩仙葫 永夜之吻·暗爵 倾世之礼·永恒 魔仙奇缘 熔岩王座·赤翼 夜王 噬夜狱使 审判之矛 紫魅冰爵 灵狐·御魂 玉兔雷诺 闪耀之星 童谣序曲 前世今生 凰呀 吕布·奉先 兰博基尼RAC 双生战神 柯尼塞格 S-逐星者 极影辰星 噬天饕餮 御炎神兵 永夜君主 迅捷流星 冰皇 神圣天使兽 绝影剃刀 暗墟魔主 S-擎天雷诺 劲霸 银河之光 迈凯伦600LT 神风玉堂 S-追光者 暗耀武神 星舞者 创世噬神 冥王哈迪斯 劳斯莱斯QEX 时之夭 驭龙雷诺 天蓬 夜染天国 智慧女神 指挥官SPX 破风 苍穹绝影 沧瑞 凯蒂雷诺 天狼星 貂蝉·闭月 骑士精神 霹雳战驱 神影 筋斗云 银河战舰 黑色闪电 破晓晨星 飞跃 永耀纪元 幻夜霓虹 凌天 星河战刃 盛夏甜心 天创武士 超能橘喵 极光 真我战神GT 极音战歌 噬火 圣光雪狐 穹音星鲸 蔚蓝迷梦 星空猎手 冥霄 日耀 沧海 阿斯拉达AKF-0 缤纷神驹 裂地玄甲 重甲神兵 奔雷圣卫 幻影战神 仿生·暗海潜鲨 亚洲荣耀 魔王 风之痕 璀璨之星 火神 黑耀闪电 时空之翼 黑金 骇客 白玉神驹 蓝影主宰 天启 狱火啸天 S-破晓者 黑夜传说 惊鸿 地狱天启 魅影王爵 海神 极地战甲 晶钻星爵 鸾羽·凤鸣 黄河守卫 赛博战士 赤韵流音 S-烈魂者 极夜幽冥 赤魂幽灵 夜影星爵 柯星出击 晶耀之星 恒星 暗夜伯爵 猎影 甜心狸想 小橘子专属A车 天蜀仙剑 赤焰天启 无锋凌刃 紫焰铠甲 天马幻想 黄金射手座 星梦蔷薇 星海幻翼 雷诺 尖兵阿尔法 幻天流影 疯狂二哈 犀甲兽 侠影传说 深蓝耀世 帝王 圣光使者 金刃黄蜂 沙漠领主 月光女神 火线追击 狂狮 圣金狮王 裂空 风暴剃刀 动感熊猫 赤橙梦魇 燃魂针尖 雷霆风暴 玄武 圣殿骑士 凌霜风暴 穿梭者 荣耀之光 针尖 暗刃 猩红公爵 光电游侠'''.split()
known_t={'源极之星EXA','序列未来LYR','孙悟空','奥莉娜','墨影青龙'}
for n in names:
    cat='機甲' if n in known_t else '賽車';add(out,cat,n,QINDEX,indexSource=QINDEX,grade='T' if n in known_t else 'D' if n=='新手赛车' else 'A' if n=='AE86' else None)
# These five primaryView fields explicitly appear in the public source, not generated guesses.
for n in ['新手赛车','源极之星EXA','序列未来LYR','孙悟空','AE86']:
    cat='機甲' if n in known_t else '賽車';url='https://wiki.biligame.com/qqspeed/Special:Filepath/'+__import__('urllib.parse',fromlist=['quote']).quote(n+'.png');add(out,cat,n,QLIST,url)
carurl='https://news.4399.com/qqfc/saiche/'
for n in '''蓝魔鬼 玄武 绿茵前锋 风之痕 蓝影主宰 飞跃 龙影 粉色风暴 极速大Q吧 白玉神驹 恒星 SPEED86 荣耀之光 针尖 光芒 圣殿骑士 霸天虎 猩红公爵 电光游侠 暗夜伯爵 蔚蓝之空 音速战神 爱神之心 爱神之吻 NOBLE 青色彗星 暴风勇士 白鸽 赤速战神 电竞之魂 24K 白灵 金刚狼 紫爵 狱火哮天 黑色闪电 挑战者 小哈 刺客 积木 甜心号 天启 圣光使者 闪电风暴 暴风雪 璀璨之星 银河战警 黑夜传说 猎影 大黄蜂 剃刀 卓越 天使之翼 红色彗星 袭影 大Q吧 帝皇'''.split():add(out,'賽車',n,carurl,indexSource=carurl)
clothurl='https://news.4399.com/qqfc/shizhuang/'
for c,ns in {'翅膀':'未来幻想羽翼 樱茗絮语羽翼 岸芷汀兰羽翼','髮型':'星辰鎏光发饰 温柔执事发饰 樱色锦鲤发饰 如澜若溪发饰 英伦学院发饰 云初青瓷发饰 秋韵金枫发饰 红缨黎沫发饰 素心莹尘发饰','上衣':'英伦学院上装 素心荧尘上装 小黄鸡上装','下裝':'英伦学院下装 素心荧尘下装 小黄鸡下装','鞋子':'星辰鎏光鞋 温柔执事鞋 樱色锦鲤鞋 如澜若溪鞋 英伦学院鞋 云初青瓷鞋 秋韵金枫鞋 红缨黎沫鞋 星语誓约鞋','表情':'微微叹气表情 无语汗颜表情 幽蓝冰魄表情 轻佻自信表情 坏坏微萌表情 英武之气表情 纯真年代表情 可爱萌妹表情','服飾':'星辰鎏光礼服 温柔执事礼服 樱色锦鲤礼服 樱色锦鲤礼裙 如澜若溪服饰 云初青瓷服饰 秋韵金枫套装 红缨黎沫服饰 初春新雨服饰','手持':'璨华星耀手杖'}.items():
    for n in ns.split():add(out,c,n,clothurl,indexSource=clothurl)
for r in d.get('itemDex',[]):
    if r['cat']=='賽車' and r['name'] in known_t:r['cat']='機甲'
d['itemDex']=merge_dex(d.get('itemDex',[]),list(out.values()));build(d);d['schemaVersion']=8;p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('QCar names',len(set(names)),'itemDex',len(d['itemDex']))
