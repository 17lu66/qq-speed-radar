import unittest
from organize import build
from enrich import find_image, image_url
class Tests(unittest.TestCase):
 def test_group(self):
  es=[dict(id=str(i),name=n,cat='賽車',start=s,end=e,source='s',mode='工坊',price=p,pity=None) for i,(n,s,e,p) in enumerate([('S-霆光','2025-04-26','2025-05-11',30),('A车S-霆光携皮肤返场','2025-04-26','2025-05-12',None),('S-霆光','2026-04-26','2026-05-11',30),('S-霆光 星翼','2026-04-26','2026-05-11',30)])];d=build({'events':es});self.assertEqual(len(d['catalog']),2);g=next(g for g in d['catalog'] if g['name']=='S-霆光');self.assertEqual(len(g['periods']),2);self.assertEqual(len(g['periods'][1]['ids']),2);self.assertIn('end',g['periods'][1]['conflicts'])
 def test_exact_image(self):
  h='<html><title>QQ飞车手游</title><article><p><img src="https://i.17173cdn.com/a.jpg"></p><p>▲海神</p><p><img src="https://i.17173cdn.com/b.jpg"></p><p>海之境套装</p></article></html>';self.assertEqual(find_image(h,'https://news.17173.com/content/01132020/a.shtml','海神'),'https://i.17173cdn.com/a.jpg');self.assertIsNone(find_image(h,'https://news.17173.com/content/01132020/a.shtml','海'))
 def test_image_allow(self):
  self.assertFalse(image_url('https://127.0.0.1/a'));self.assertFalse(image_url('https://i.17173cdn.com@evil.test/a'))
