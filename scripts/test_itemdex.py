import unittest
from itemdex import article_items,merge_dex,add,wiki_items,clean_caption,propagate
class ItemDexTests(unittest.TestCase):
 def test_opening(self):
  html='<article><h1>QQ飞车手游 新活动</h1><p>开场show·角璃首发</p><p><img src="https://i.17173cdn.com/test.gif"></p><p>开场show·角璃</p></article>'
  rows=article_items(html,'https://news.17173.com/test');self.assertEqual(len(rows),1);self.assertEqual(rows[0]['cat'],'開場秀');self.assertEqual(rows[0]['media'][0]['kind'],'動圖')
 def test_pc(self):
  self.assertFalse(article_items('<h1>QQ飞车端游</h1><article><p>开场show·角璃首发</p></article>','https://news.17173.com/test'))
 def test_no_generic_image(self):
  self.assertIsNone(clean_caption('点击查看全部奖励'));self.assertIsNone(clean_caption('活动图片'))
 def test_merge(self):
  a={};b={};add(a,'開場秀','开场show·角璃','https://a.test');add(b,'開場秀','开场show·角璃','https://b.test','https://i.17173cdn.com/test.gif');r=merge_dex(list(a.values()),list(b.values()));self.assertEqual(len(r),1);self.assertEqual(len(r[0]['sources']),2);self.assertEqual(len(r[0]['media']),1)
 def test_wiki(self):
  html='<div id="mw-content-text"><ul><li><a href="/qqspeed/海神">海神</a></li><li><a href="/qqspeed/赛车图鉴">赛车图鉴</a></li></ul></div>';r=wiki_items(html,'https://wiki.biligame.com/qqspeed/赛车图鉴','賽車');self.assertEqual([x['name'] for x in r],['海神'])
