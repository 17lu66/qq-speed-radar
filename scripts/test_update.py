import unittest
from update import parse_archive, allowed, dates, merge, event
class Tests(unittest.TestCase):
    def test_platform(self):
        self.assertFalse(allowed('https://speed.qq.com/a','QQ飞车手游官网'))
        self.assertFalse(allowed('https://pd.qq.com/g/other/post/x','QQ飞车手游官方频道'))
        self.assertTrue(allowed('https://pd.qq.com/g/qqspeedm/post/x','QQ飞车手游官方频道'))
        self.assertFalse(allowed('https://news.qq.com/a','QQ飞车端游官方号'))
    def test_archive(self):
        html='''<div>2026-12-01 ~ 2027-01-24</div><h3>40抽永久A车福利</h3><p>任务抽奖</p><a href="https://pd.qq.com/g/qqspeedm/post/x">来源：QQ飞车手游官方频道</a><div>2026-12-01 ~ 2026-12-31</div><h3>端游限定皮肤返场</h3><p>抽奖</p><a href="https://speed.qq.com/a">来源：QQ飞车手游官网</a><div>#026 2026-12-15</div><h3>本周活动</h3><p>① 墨色星辞动作套装上新：2026年12月18日-2027年1月23日，寻宝-星愿宝盒；② A车剑芯返场：12月16日-12月22日，寻宝-工坊。</p><a href="https://pd.qq.com/g/qqspeedm/post/y">来源：QQ飞车手游官方频道</a>'''
        e,n,s,count=parse_archive(html)
        self.assertEqual(count,2);self.assertEqual(len(e),3);self.assertTrue(all(x['pity'] is None for x in e));self.assertEqual(e[1]['end'],'2027-01-23');self.assertEqual(len(n),2)
        self.assertTrue(all('端游' not in x['name'] for x in e))
    def test_date(self):
        self.assertEqual(dates('12月28日-1月5日',2026,12),('2026-12-28','2027-01-05'))
        self.assertIsNone(dates('2月30日-3月5日',2026,2))
    def test_merge(self):
        e=event('剑芯限时返场','寻宝-工坊','2026-12-16','2026-12-22','s');old={'events':[dict(e,id='curated',price=30)],'sources':{'s':{}}}
        from organize import build
        out=merge(old,[e],[],{}); self.assertEqual(next(x for x in out['events'] if x['id']=='curated')['price'],30); self.assertEqual(len(build(out)['catalog']),1); self.assertEqual(len(out['catalog'][0]['periods']),1)
if __name__=='__main__': unittest.main()
