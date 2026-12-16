import unittest
from unittest.mock import patch
from crossweb import parse,valid_url,publication,search,discover
from update import merge
class CrossTests(unittest.TestCase):
    def test_reject_platform_and_hosts(self):
        for url in ['https://speed.qq.com/a','https://pd.qq.com/g/other/post/a','https://wiki.biligame.com/other/a','http://news.17173.com/a','https://news.17173.com.evil.com/a','https://news.17173.com:99/a']:self.assertFalse(valid_url(url))
        raw='<h1>QQ飞车端游返场</h1><article>QQ飞车手游 返场</article>'
        self.assertEqual(parse(raw,'https://news.17173.com/content/05132025/123.shtml'),([],None,{}))
    def test_dated_event(self):
        raw='<h1>QQ飞车手游本周活动</h1><article><h2>骑宠冰晶独角兽限时返场</h2><p>5月17日-5月25日，限时返场寻宝-骑宠幻境</p></article>'
        es,n,ss=parse(raw,'https://news.17173.com/content/05132025/123.shtml');self.assertTrue(es);self.assertEqual(es[-1]['start'],'2025-05-17');self.assertIsNone(es[-1]['pity']);self.assertEqual(n['date'],'2025-05-13')
    def test_social_not_dated_event(self):
        raw='<h1>QQ飞车手游 佛系明珠返场爆料</h1><article>佛系明珠 QQ飞车手游 返场 2025年5月17日-5月25日</article>'
        es,n,ss=parse(raw,'https://www.sina.cn/news/detail/5370922610463765.html');self.assertFalse(es);self.assertIsNotNone(n)
    def test_search_rss(self):
        with patch('crossweb.fetch',return_value=b'<rss><channel><item><link>https://speedm.qq.com/a</link></item></channel></rss>'):
            self.assertEqual(search('Bing','test'),['https://speedm.qq.com/a'])
    def test_search_ddg(self):
        with patch('crossweb.fetch',return_value=b'<a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fspeedm.qq.com%2Fa">test</a>'):
            self.assertEqual(search('DuckDuckGo','test'),['https://speedm.qq.com/a'])
    def test_missing_publication(self):
        raw='<h1>QQ飞车手游返场活动</h1><article><h2>骑宠冰晶独角兽限时返场</h2><p>5月17日-5月25日，限时返场</p></article>'
        es,n,_=parse(raw,'https://m.ali213.net/news/abc.html');self.assertFalse(es);self.assertTrue(n)
    def test_total_failure_preserves_data(self):
        old={'events':[],'sources':{},'news':[]}
        with patch('crossweb.fetch',side_effect=OSError('offline')):
            es,n,s,st=discover(old)
        self.assertFalse(es);self.assertFalse(n);self.assertFalse(st['Bing']['ok']);self.assertFalse(st['DuckDuckGo']['ok']);self.assertEqual(old['crossStats']['queries'],10)
if __name__=='__main__':unittest.main()
