import json,unittest,tempfile,subprocess,shutil
from pathlib import Path
from unittest.mock import patch
from bulk_catalog import qcar_read,qcar_import,qcar_names,old_cards,category_members,archive_links,image_info,video_metadata,exact_video_title
from itemdex import merge_dex,media_url
from video_frames import extract,reusable,discover
class BulkTests(unittest.TestCase):
 def test_qcar(self):
  raw=json.dumps([{'name':'源极之星EXA','class':'T','primaryView':'https://wiki.biligame.com/qqspeed/Special:Filepath/%E6%B5%8B.png','baseSpeed':203.9,'skins':[{'name':'测试皮肤','image':'https://patchwiki.biligame.com/a.png'}]},{'name':'AE86','class':'A'}]);r=qcar_import(qcar_read(raw));self.assertEqual(len(r),3);self.assertEqual(r[0]['cat'],'機甲');self.assertEqual(r[0]['specs']['baseSpeed'],203.9);self.assertEqual(r[1]['cat'],'賽車皮膚');self.assertEqual(r[2]['grade'],'A')
 def test_module(self):
  r=qcar_names('<div id="mw-content-text"><a href="/qqspeed/模块:QCar/data/AE86.json">QCar/data/AE86.json</a><a href="/qqspeed/模块:QCar/data/@all.json">all</a></div>');self.assertEqual([x['name'] for x in r],['AE86'])
 def test_old(self):
  html='<title>QQ飞车手游赛车大全</title><a href="/qqfc/saiche/b/m/857397.html"><img data-src="https://newsimg.5054399.com/a.png"/>蓝魔鬼</a>';r=old_cards(html,'https://news.4399.com/qqfc/saiche/','賽車');self.assertEqual(len(r),1);self.assertEqual(r[0]['grade'],'B');self.assertTrue(r[0]['media']);self.assertFalse(old_cards(html.replace('手游','端游'),'https://news.4399.com/qqfc/saiche/','賽車'))
 def test_archive_scope(self):
  h='<a href="/z/qqfcsy/content/01012020/a.shtml">赛车展示</a><a href="/content/01012020/b.shtml">QQ飞车端游赛车</a><a href="/content/01012020/c.shtml">QQ飞车手游新活动</a>';self.assertEqual(len(archive_links(h,'https://news.17173.com/z/qqfcsy/list/list-yxzl.shtml')),2)
 def test_image_info(self):
  obj={'query':{'pages':[{'title':'File:AE86.png','imageinfo':[{'url':'https://patchwiki.biligame.com/a.png'}]},{'title':'File:unknown.png','missing':True}]}};self.assertEqual(list(image_info(json.dumps(obj))),['ae86png'])
 def test_continue(self):
  r,c=category_members('{"query":{"categorymembers":[{"title":"海神"}]},"continue":{"cmcontinue":"next","continue":"-||"}}');self.assertEqual(c['cmcontinue'],'next')
 def test_video(self):
  h='<title>QQ飞车手游 海神 实机展示</title><meta property="og:image" content="https://i0.hdslb.com/test.jpg">';r=video_metadata(h,'https://www.bilibili.com/video/BVtest','海神');self.assertTrue(r['cover']);self.assertFalse(exact_video_title('QQ飞车端游 海神 展示','海神'));self.assertFalse(exact_video_title('QQ飞车手游 海神 多款合集 展示','海神'))
 def test_frame_license(self):
  v={'@type':'VideoObject','name':'QQ飞车手游 海神 展示','contentUrl':'https://game.gtimg.cn/test.mp4','license':'https://creativecommons.org/licenses/by/4.0/'};self.assertTrue(discover('<script type="application/ld+json">'+json.dumps(v)+'</script>',lambda t:True));v.pop('license');self.assertFalse(discover('<script type="application/ld+json">'+json.dumps(v)+'</script>',lambda t:True));self.assertFalse(reusable('https://example.com/license'))
 @unittest.skipUnless(shutil.which('ffmpeg'),'ffmpeg not installed')
 def test_actual_extract(self):
  with tempfile.TemporaryDirectory() as tmp:
   src=Path(tmp)/'synthetic.mp4';dst=Path(tmp)/'frame.webp';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','lavfi','-i','color=c=blue:s=160x90:d=3','-c:v','libx264',str(src)],check=True);extract(src,dst);self.assertTrue(dst.read_bytes().startswith(b'RIFF'))
