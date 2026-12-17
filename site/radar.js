'use strict'
const $=id=>document.getElementById(id),esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])),safe=u=>/^https:\/\/[^/]+\//.test(u)?esc(u):'#',norm=s=>String(s||'').normalize('NFKC').toLowerCase().replace(/[\s·.／\-]/g,''),day=()=>new Date(Date.now()+28800000).toISOString().slice(0,10),diff=(a,b)=>Math.round((Date.parse(a)-Date.parse(b))/86400000),uid=()=>crypto.randomUUID()
const user=localStorage.getItem('radar-user')||'',prefix='qqradar:'+user,read=(k,d)=>{try{return JSON.parse(localStorage.getItem(prefix+k))??d}catch{return d}},write=(k,v)=>{try{localStorage.setItem(prefix+k,JSON.stringify(v))}catch{alert('本機空間不足，請先備份')}}
let accounts=JSON.parse(localStorage.getItem('radar-list')||'{"":"主帳號"}'),p=Object.assign({tasks:[],done:{},owned:[],inventory:[],assets:{},expenses:[],play:[],tracks:[],dates:{},benefits:{},pass:{},plans:{},history:[],notes:{},flags:[],favorites:[]},read('personal-v5',{})),wishes=read('wishes',[]),opts=read('display',{}),page=0,db=[],core,stats,parts={},q='',category='',filter='',limit=24,newsQ='',compare=[],current,slide=0,urls=[],pool=0,month=day().slice(0,7),scrolls=[],selDay=''
const save=()=>{write('personal-v5',p);write('wishes',wishes);write('display',opts)},screenEl=$('screen'),sheet=$('sheet'),zoom=$('zoom'),btn=(t,a,v='',cls='')=>'<button class="'+cls+'" data-'+a+'="'+esc(v)+'">'+esc(t)+'</button>',go=(t,v)=>btn(t,'go',v,'text'),link=(n,u,t='')=>'<a class="link" href="'+safe(u)+'" rel="noopener noreferrer" target="_blank"><small>'+esc(t)+'</small>'+esc(n)+' ↗</a>',classic=(n,h)=>'<a class="link" href="classic.html#'+h+'">'+esc(n)+' →</a>',empty='<section class="mut">目前沒有符合的紀錄</section>',get=async file=>{let res=await fetch(file,{cache:'no-cache'});if(!res.ok)throw Error(file);return res.json()}
const icon=['M3 10L12 3L21 10V21H15V14H9V21H3Z','M3 4H8Q12 4 12 7Q12 4 16 4H21V19H16Q12 19 12 21Q12 19 8 19H3ZM12 7V21','M12 12L19 5M12 3A9 9 0 1 0 21 12M12 7A5 5 0 1 0 17 12','M3 4H10V11H3ZM14 4H21V11H14ZM3 15H10V21H3ZM14 15H21V21H14Z','M12 3A4 4 0 1 0 12 11A4 4 0 1 0 12 3M4 21Q4 14 12 14Q20 14 20 21Z']
const names=['首頁','百科','情報','工具','我的'],dateKey=t=>{let d=new Date(day());d.setUTCDate(d.getUTCDate()-(d.getUTCDay()+6)%7);return t.cycle==='daily'?day():t.cycle==='weekly'?d.toISOString().slice(0,10):'once'},done=t=>p.done[t.id]===dateKey(t),hist=r=>r.h.map(ids=>core.events[ids[0]]),active=e=>e.start<=day()&&(e.end?e.end>=day():e.start===day()),live=r=>hist(r).some(active),has=(list,r)=>list.some(x=>x.id===r.i||x.radar===r.i||x.name===r.n&&(!x.cat||x.cat===r.c)),owned=r=>has(p.owned,r),wanted=r=>has(wishes,r)||wishes.some(w=>r.h.flat().includes(w.id)),row=i=>db.find(r=>r.i===i)
function photo(r){return '<div class="photo">'+(r.p[0]?'<img loading="lazy" decoding="async" data-pic="'+r.i+'" alt="'+esc(r.n)+'" src="'+safe(r.p[0])+'">':'暫缺外觀 · 查來源')+'</div>'}
function tile(r){let e=hist(r).find(active)||hist(r)[0];return '<button class="tile" data-item="'+r.i+'">'+photo(r)+(owned(r)||wanted(r)||live(r)?'<span class="flag">'+(owned(r)?'已擁有':wanted(r)?'♥ 願望':'進行中')+'</span>':'')+'<small>'+esc([r.g,r.c,e&&active(e)&&e.end?e.end.slice(5)+' 止':r.x||r.f].filter(Boolean).join(' · '))+'</small><strong>'+esc(r.n)+'</strong>'+(wanted(r)?'<small class="hot">'+esc(wishCost(r))+'</small>':'')+'</button>'}
const cards=(rs,cls='grid')=>rs.length?'<div class="'+cls+'">'+rs.map(tile).join('')+'</div>':empty
function tasks(all=false){return p.tasks.filter(t=>all||(!t.until||t.until>=day())).map(t=>'<div class="row"><input aria-label="完成任務" type="checkbox" data-task="'+esc(t.id)+'" '+(done(t)?'checked':'')+'><span>'+(done(t)?'<s>':'')+esc(t.title)+(done(t)?'</s>':'')+'<small>'+({daily:'每日',weekly:'每週',once:'單次'}[t.cycle])+' '+esc(t.until)+'</small></span>'+(all?btn('↑','up',t.id)+btn('編輯','edit',t.id):'')+'</div>').join('')||'<small>沒有待辦，按「新增」安排今天要做的事。</small>'}
function wishCost(r){
 let e=hist(r).find(active)
 if(!e)return ''
 let exact=core.rules.find(a=>a.confirmed&&a.name===r.n&&a.asOf===e.start)
 if(exact?.price)return '上限差 '+Math.max(0,exact.hi*exact.price-(p.assets.diamond||0))+' 鑽'
 if(e.mode==='商城直購'&&e.unit==='鑽石'&&e.price)return '尚差 '+Math.max(0,e.price-(p.assets.diamond||0))+' 鑽'
 return '當期上限未確認'
}
function home(){
 let a=db.filter(live).sort((x,y)=>(hist(x).find(active).end||'9').localeCompare(hist(y).find(active).end||'9')),t=p.tasks.filter(t=>!t.until||t.until>=day()),count=t.filter(done).length
 return (!opts.seen?'<section><b>第一次使用？</b><p>在百科搜尋車名或「全部開場秀」。點圖卡查看來源、收藏和返場紀錄。資產與任務只存在這個瀏覽器。</p>'+btn('開始使用','seen')+btn('跳過','seen','','text')+'</section>':'')+
 '<section class="hero"><small>'+day()+'　／　QQ 飛車手遊 · 陸服</small><h1>今天還有 '+(t.length-count)+' 件待辦</h1><small>已完成 '+count+' / '+t.length+'　 · 　'+a.length+' 件物品活動中</small><div class="row">'+btn('搜尋圖鑑　↗','go',1)+'<span></span>'+btn(opts.pin||'保底試算','pin')+'</div></section>'+
 '<h2>今日清單'+btn('＋ 新增','edit','','text')+'</h2><section>'+tasks()+'</section>'+
 (db.some(wanted)?'<h2>我的願望'+go('查看全部','wish')+'</h2>'+cards(db.filter(wanted).slice(0,8),'strip'):'')+
 '<h2>近期截止'+go('當期返場 →','live')+'</h2>'+cards(a.slice(0,8),'strip')+
 '<h2>免費福利'+go('進度','benefits')+'</h2>'+core.benefits.filter(active).map(b=>classic(b.title+' · '+b.end+' 止','benefits')).join('')+
 '<h2>最新情報'+go('全部','2')+'</h2>'+core.news.filter(n=>n.date).sort((a,b)=>b.date.localeCompare(a.date)).slice(0,3).map(newsLink).join('')+
 '<small>資料檢查 '+esc(stats.checked)+' · '+db.length+' 件已建檔</small>'
}
function library(){
 let cats=['','賽車','機甲','賽車皮膚','機甲皮膚','服飾','開場秀','寵物','騎寵','賽道',...Object.keys(stats.counts)]
 return '<h1>物品百科</h1><input id="query" type="search" placeholder="搜尋車名、全部開場秀、當期返場…" value="'+esc(q)+'"><div class="strip">'+['','進行中','願望','已擁有','有圖片','長期未返場'].map(x=>btn(x||'全部','filter',x,x===filter?'on':'')).join('')+'</div><select id="cat" aria-label="分類">'+[...new Set(cats)].map(c=>'<option value="'+esc(c)+'" '+(category===c?'selected':'')+'>'+esc(c||'所有分類')+'　'+(stats.counts[c]||db.length)+'</option>').join('')+'</select><div class="strip">'+cats.slice(1,10).map(c=>btn(c,'category',c,c===category?'on':'')).join('')+'</div><div id="results"></div>'
}
function results(){
 let k=norm(q).replace(/所有|全部|最近|歷史|历史|上次|何時|何时|什麼時候|什么时候|當期|当期|現在|現在的|返場|返场|多少|保底|這個|这个|尋寶|寻宝/g,'').replace(/開場秀|开场秀|開場show/g,'开场show').replace(/魔法套裝|魔法套装/g,'魔法').replace(/套装|套裝/g,'服飾').replace('赛车','賽車').replace('机甲','機甲').replace('宠物','寵物').replace('赛道','賽道').replace('皮肤','皮膚').replace('雲旌','云旌').replace('星愿宝盒','星願寶盒').replace('宠物秘境','寵物秘境').replace('机甲珍宝','機甲珍寶').replace('魔法衣橱','魔法衣櫥').replace('機甲珍宝','機甲珍寶')
 if(/保底|尋寶|寻宝/.test(q)){
 let choices=core.rules.map((r,j)=>({r,j})).filter(({r})=>!k||norm(r.name+r.mode+r.unit).includes(k))
 $('results').innerHTML='<h2>符合的歷史獎池</h2>'+choices.map(({r,j})=>btn([r.name,r.mode,r.confirmed?'歷史上限':'估算',r.hi+r.unit].join(' '),'rule',j,'full')).join('')+(!choices.length?'查無該期已核實保底':'')
 if(!k||choices.length)return
 }
 let ret=/返場|返场/.test(q),now=/當期|当期|現在/.test(q)
 let out=db.filter(r=>(!category||category===r.c)&&(!k||(['賽車','機甲','寵物','賽道','服飾','開場秀'].includes(k)?r.c===k:[r.n,r.t,r.c,...r.a,r.m,r.x,r.g,r.f,...hist(r).map(e=>e.mode)].some(v=>norm(v).includes(k))||k==='魔法'&&r.c==='服飾'&&/魔法/.test(r.x+r.m)))&&(!ret||hist(r).some(e=>e.kind==='返場'&&(!now||active(e))))&&(!now||live(r))&&(!filter||({'進行中':live,'願望':wanted,'已擁有':owned,'有圖片':x=>x.p.length,'長期未返場':x=>{let e=hist(x).find(e=>e.kind==='返場'&&e.start<=day());return e&&!live(x)&&diff(day(),e.end||e.start)>180}}[filter])(r)))
 out.sort((a,b)=>Number(norm(b.n)===k||norm(b.t)===k)-Number(norm(a.n)===k||norm(a.t)===k)||((hist(b)[0]?.start||'').localeCompare(hist(a)[0]?.start||''))||b.p.length-a.p.length)
 let recent=ret&&k&&out.length?hist(out[0]).find(e=>e.kind==='返場'&&e.start<=day()):null
 $('results').innerHTML=(/保底|尋寶|寻宝/.test(q)?btn('查詢尋寶規則與保底','go',3,'solid full'):'')+(recent?'<section>'+esc(out[0].n)+' 最近收錄返場　'+recent.start+' ～ '+esc(recent.end)+'</section>':'')+'<div class="row"><small>'+out.length+' 筆 · 已擁有 '+out.filter(owned).length+(filter==='長期未返場'?' · 已逾 180 天':'')+'</small>'+btn('清除篩選','clear','','text')+'</div>'+cards(out.slice(0,limit))+(out.length>limit?btn('載入更多','more','','full'):'')
}
const newsLink=n=>link(n.title,n.url,[n.level,n.date].filter(Boolean).join(' · '))
function intel(){return '<h1>情報站</h1><div class="strip">'+['','佛系明珠','概率','返场','停机','赛道','宠物','马特车库','赛季','联动'].map(t=>btn(t||'全部','topic',t,newsQ===t?'on':'')).join('')+'</div>'+btn('當期返場','go','live')+' '+btn('返場月曆','calendar')+' '+btn('資料健康','health')+'<p class="mut">玩家情報尚待官方確認。官網索引請點原文查看日期。</p>'+core.news.filter(n=>!newsQ||(n.title+n.level).includes(newsQ)).map(newsLink).join('')}
async function full(r){let h=r.i[1];if(!parts[h])parts[h]=await get('part-'+h+'.json');return parts[h][r.i]}
function modal(title,html){sheet.innerHTML='<div class="row close"><strong>'+esc(title)+'</strong>'+btn('關閉 ×','close')+'</div>'+html;if(!sheet.open)sheet.showModal();sheet.scrollTop=0}
async function detail(id){
 let r=current=row(id);modal(r.n,'載入中…');let x
 try{x=await full(r);if(!x||x.name!==r.n)throw Error()}catch{x={sources:[],images:r.p,info:'詳細資料未快取，連線後重試。'}}
 if(!sheet.open||current!==r)return
 urls=x.images;slide=0
 let hs=hist(r),rs=hs.filter(e=>e.kind==='返場'&&e.start<=day()),last=rs[0],interval=rs.slice(1).map((e,i)=>diff(rs[i].start,e.start))
 let refs=core.news.filter(n=>n.level==='騰訊官網'&&n.title.includes(r.n))
 let prices=r.h.flat().map(i=>core.events[i]).filter(e=>e.price&&e.unit)
 let lows=[...new Set(prices.map(e=>e.unit))].map(u=>u+' 最低記錄單價 '+Math.min(...prices.filter(e=>e.unit===u).map(e=>e.price)))
 let rel=db.filter(a=>a.i!==id&&(a.n===x.parent||a.n.startsWith(r.n+' ')||a.n.startsWith(r.n+'·')||r.a.some(s=>a.n.startsWith(s+' '))))
 modal(r.n,'<small>'+esc([r.c,r.g,r.f,r.x,r.t!==r.n?r.t:'',...r.a].filter(Boolean).join(' · '))+'</small>'+
 (urls.length?'<div class="strip">'+urls.map((u,j)=>'<button style="width:90%" data-zoom="'+j+'"><img loading="lazy" style="width:100%;height:180px;object-fit:contain" src="'+safe(u)+'" alt="'+esc(r.n)+'"></button>').join('')+'</div><small>點圖放大 · '+urls.length+' 張 · 外觀以原文為準</small>':'<section>暫無已配對圖片，請查看下方來源。</section>')+
 '<div class="strip">'+btn(wanted(r)?'♥ 已許願':'♡ 願望','wish',id)+btn(owned(r)?'✓ 已擁有':'＋ 擁有','own',id)+btn(has(p.favorites,r)?'★ 最愛':'☆ 最愛','fav',id)+btn('加入比較','compare',id)+btn('糾錯','fix',id)+'</div>'+
 (x.traits?'<h2>特性紀錄</h2>'+x.traits.map(t=>link(t[2],t[0],t[1]+' 年 · 依公告版本查看')).join(''):'')+(x.info?'<p>'+esc(x.info)+'</p>':'')+(x.skill?'<h2>滿級技能</h2>'+x.skill.map((s,j)=>'<article><b>'+['幼體','成長體','完全體'][j]+'</b><p>'+esc(s)+'</p></article>').join(''):'')+
 (refs.length?'<h2>相關攻略</h2>'+refs.slice(0,4).map(newsLink).join(''):'')+(lows.length?'<small>'+esc(lows.join(' ／ '))+'（不同貨幣請分開核對）</small>':'')+'<h2>返場紀錄 · '+rs.length+' 次</h2><small>'+(last?'距最近一次開始 '+diff(day(),last.start)+' 天':'尚無已收錄返場')+(interval.length?'　間隔 '+interval.join('、')+' 天':'')+'</small>'+
 r.h.map(ids=>{let e=core.events[ids[0]],conf=['end','mode','price','pity'].some(f=>new Set(ids.map(i=>core.events[i][f]).filter(Boolean)).size>1);return '<article><b>'+esc(e.kind)+'　'+e.start+'</b>'+(conf?'<p class="hot">來源有差異，請對照原文</p>':'')+ids.map(i=>{let a=core.events[i],s=core.sources[a.source];return link([a.mode,a.notes,a.end?'至 '+a.end:'結束未定',a.price?'單價 '+a.price+' · '+a.unit:'',a.pity?'當期上限 '+a.pity+' '+a.unit:''].filter(Boolean).join(' · '),s.url,s.level)}).join('')+btn('查成本與保底','plan',e.id)+'</article>'}).join('')+
 (rel.length?'<h2>相關項目</h2>'+cards(rel,'strip'):'')+'<h2>資料來源</h2>'+x.sources.map(u=>link(new URL(u).hostname,u)).join('')+'<label>私人筆記／改裝／搭配<textarea id="note">'+esc(p.notes[id])+'</textarea></label>'+btn('儲存筆記','note',id))
}
function field(id,name,v='',type='number'){return '<label>'+esc(name)+'<input id="'+id+'" type="'+type+'" '+(type==='number'?'min="0" step="any"':'')+' value="'+esc(v)+'"></label>'}
const money=(m)=>p.expenses.filter(e=>e.date.startsWith(day().slice(0,m))).reduce((s,e)=>s+e.amount,0)
function tools(){
 let r=core.rules[pool],point=r.mode.includes('點券'),z=p.plans[pool]||{},stock=p.inventory.find(t=>norm(t.name)===norm(r.unit)&&(!t.expiry||t.expiry>=day()))
 return '<h1>尋寶與預算</h1><section><select id="pool">'+core.rules.map((a,i)=>'<option value="'+i+'" '+(i===pool?'selected':'')+'>'+esc([a.mode,a.name||a.asOf,a.unit].join(' · '))+'</option>').join('')+'</select><p><b>'+esc(r.lo+'～'+r.hi+' '+r.unit)+'</b> · '+(r.confirmed?'歷史公告上限':'玩家歷史區間')+'</p><small>'+esc(r.note)+'</small>'+link('查閱資料依據',core.sources[r.source]?.url,r.asOf)+
 '<div class="duo">'+field('spent','已使用道具數',z.spent||0)+field('stock','現有 '+r.unit,stock?.count??z.stock??0)+field('bal',point?'可用點券':'可用鑽石',p.assets[point?'point':'diamond']??0)+field('discount','實付比例 %',z.discount??100)+field('rate','每人民幣換鑽石',opts.rate||10)+field('fx','每人民幣換台幣',opts.fx??'')+'</div>'+btn('套用舊版批量折扣','batch')+' '+btn('儲存進度','progress')+'<div id="cost"></div></section>'+
 '<details><summary>必得條件和機率怎麼看？</summary><p>2019 年 3 月魔法衣櫥的稀有獎勵門檻為 400 幸運值，不能直接換算成 400 抽。九周年福利需 40 抽，從 4 輛候選車選 1 輛。</p>'+link('2019 年更新公告','https://news.17173.com/z/qqfcsy/content/03272019/182853781.shtml')+'<p>第 245 期公示，蓝泪星冕服饰平均 0.04%，绝冕浮庭平均 0.05%。工坊剑芯·曳影的 7% 包含永久及 7 天兩種獎勵。</p>'+link('第 245 期機率原圖','https://ossweb-img.qq.com/upload/webplat/info/speedm/20261210/1796908552109350.png')+'</details>'+
 '<div class="duo">'+btn('返場月曆','calendar')+btn('比較清單 '+compare.length,'versus')+btn('資料健康','health')+btn('編輯與審核','review')+'</div><h2>進階工具</h2>'+[['自訂獎池與折扣','calc'],['遊玩時數、消費、通行證、賽道最佳成績','tools'],['著裝度、自訂活動與資料管理','mine'],['免費福利進度','benefits'],['活動完整檔案','events']].map(x=>classic(...x)).join('')
}
const num=k=>Number($(k).value)
function cost(){
 if(core.rules[pool].eventOnly){
 let r=core.rules[pool],n=num('spent')
 $('cost').innerHTML=!Number.isInteger(n)||n<0?'請檢查次數':'<article><b>尚需至多 '+Math.max(0,r.hi-n)+' 次</b><p>'+(r.hi===2?'剩餘人民幣 '+(n>=2?0:n===1?12:18)+' 元':'每組需 1 個聯名兌換碼，依套餐實價計算。')+'</p></article>'
 return
 }
 let r=core.rules[pool],point=r.mode.includes('點券'),s=num('spent')+num('stock'),d=num('discount'),a=num('bal'),rate=num('rate'),fx=num('fx')
 if(![s,a].every(v=>Number.isSafeInteger(v)&&v>=0)||!['spent','stock','bal'].every(k=>$(k).value!==''&&num(k)>=0)||d<=0||d>100||rate<=0||fx<0){$('cost').textContent='請確認庫存、折扣與匯率';return}
 let need=x=>Math.max(0,x-s),price=x=>Math.max(0,Math.ceil(need(x)*r.price*d/100)-a),max=price(r.hi)/rate
 $('cost').innerHTML='<hr><small>剩餘需求 '+need(r.lo)+'～'+need(r.hi)+' 個 × 單價 '+r.price+' × '+d+'%，再扣餘額</small><h2>還差 '+price(r.lo)+'～'+price(r.hi)+(point?' 點券':' 鑽石')+'</h2>'+(!point?'<p>高端估算 ¥'+max.toFixed(2)+(fx?' ／ NT$'+Math.ceil(max*fx):'')+'</p>'+((p.budget!=null&&max+money(7)>p.budget)||(p.year!=null&&max+money(4)>p.year)?'<b class="hot">超過剩餘預算</b>':''):'')+'<small>以道具數粗估，不含抽取返還、免費次數及分包差異。實際規則以當期公告為準。</small>'
}
function mine(){return '<h1>我的管家</h1><div class="row"><select id="switch">'+Object.entries(accounts).map(([k,n])=>'<option value="'+esc(k)+'" '+(k===user?'selected':'')+'>'+esc(n)+'</option>').join('')+'</select>'+btn('＋ 帳號','adduser')+'</div>'+
 '<section><h3>我的圖鑑　'+db.filter(owned).length+' / '+db.length+'</h3><div class="strip">'+btn('收藏圖鑑','go','owned')+btn('願望清單','go','wish')+btn('我的最愛','favs')+'</div><small>遊玩 '+p.play.length+' 次 · '+p.play.reduce((a,x)=>a+x.min,0)+' 分鐘　／　本月 ¥'+money(7).toFixed(2)+' · 本年 ¥'+money(4).toFixed(2)+'</small></section>'+
 '<details open><summary>資產與預算</summary><div class="duo">'+[['diamond','鑽石'],['gold','金幣'],['point','點券'],['dress','著裝度'],['rank','排位段位']].map(([k,n])=>field(k,n,p.assets[k],k==='rank'?'text':'number')).join('')+field('budget','月預算 ¥',p.budget)+field('year','年預算 ¥',p.year)+field('crown','皇冠到期',p.dates.crown,'date')+'</div>'+btn('更新資產','assets','','solid full')+btn('貼上 RadarSync 數字','paste')+classic('道具庫存與到期日','profile')+p.history.slice(0,6).map(a=>'<small>'+esc(a.date)+' · 鑽 '+esc(a.diamond)+' · 券 '+esc(a.point)+'</small>').join('')+'</details>'+
 '<details open><summary>管理待辦</summary>'+tasks(true)+btn('新增待辦','edit','','full')+'</details>'+classic('記帳、遊玩計時、通行證與成績','tools')+
 '<details><summary>外觀與首頁</summary><div class="strip">'+['深色','淺色','黑金'].map((x,j)=>btn(x,'theme',['dark','light','gold'][j])).join('')+'</div>'+btn('標準字','font',16)+' '+btn('較大字','font',19)+'<p>首頁捷徑</p><div class="strip">'+['保底試算','開場秀','願望清單','返場月曆'].map(t=>btn(t,'shortcut',t,opts.pin===t?'on':'')).join('')+'</div></details>'+
 '<details><summary>備份與還原</summary><small>僅此帳號。請保管好下載的私人檔案，不要上傳到 GitHub。</small>'+btn('匯出備份','backup')+'<input type="file" id="restore" accept=".json">'+btn('還原上一次本機快照','undo')+'</details>'+btn('重新取得最新版本','reload','','full')+'<small>飛車雷達 Pro V9.0 · 資料僅存本機。Safari 分享 → 加入主畫面。不同瀏覽器可能需要匯入備份。</small>'}
function render(){
 document.documentElement.dataset.theme=opts.theme||'dark';document.documentElement.style.fontSize=(opts.font||16)+'px'
 $('account').textContent=accounts[user].slice(0,10)
 document.querySelector('nav').innerHTML=names.map((n,j)=>'<button data-go="'+j+'" class="'+(page===j?'on':'')+'"><svg viewBox="0 0 24 24"><path d="'+icon[j]+'"/></svg>'+n+'</button>').join('')
 screenEl.innerHTML=[home,library,intel,tools,mine][page]();if(page===1)results();if(page===3){let eventOnly=core.rules[pool].eventOnly;for(let k of ['stock','bal','discount','rate','fx'])$(k).parentElement.hidden=!!eventOnly;document.querySelector('[data-batch]').hidden=!!eventOnly;cost()}
 $('hint').textContent=navigator.onLine?'':'離線瀏覽 · 僅能開啟已快取的內容'
}
function navigate(n){sheet.close();scrolls[page]=scrollY;page=Number(n);render();scrollTo(0,scrolls[page]||0)}
function search(s='',f='',c=''){q=s;filter=f;category=c;limit=24;scrolls[1]=0;navigate(1);scrollTo(0,0)}
function edit(id){let t=p.tasks.find(t=>t.id===id)||{};modal('編輯待辦',field('taskName','任務',t.title,'text')+'<select id="cycle">'+['daily','weekly','once'].map((v,i)=>'<option value="'+v+'" '+(v===t.cycle?'selected':'')+'>'+['每日','每週','單次／限時'][i]+'</option>').join('')+'</select>'+field('until','截止日（可選）',t.until,'date')+btn('儲存任務','task-save',id,'solid')+' '+(id?btn('刪除','delete',id):''))}
function calendar(){let ds=new Set();for(let r of db)for(let e of hist(r))if(e.kind==='返場'&&e.start.startsWith(month))ds.add(e.start)
 modal('返場月曆','<input type="month" id="month" value="'+month+'"><small>顯示有返場開始的日期</small><div class="strip">'+[...ds].sort().map(d=>btn(d.slice(-2)+' 日','date',d,d===selDay?'on':'')).join('')+'</div>'+cards(db.filter(r=>hist(r).some(e=>e.kind==='返場'&&e.start.startsWith(selDay||month)))))}
function download(x,name){let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(x)],{type:'application/json'}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
function backup(){return {version:9,personalV5:p,wishes,display:opts,custom:read('custom',[]),settings:read('settings',{})}}
function restore(x){let a=x.personalV5;if(!a||!['tasks','inventory','owned','expenses','play','tracks'].every(k=>Array.isArray(a[k])&&a[k].every(y=>y&&typeof y.id==='string'))||!Array.isArray(x.wishes)||!x.wishes.every(w=>w&&typeof w.name==='string')||!['plans','notes','assets','done','dates'].every(k=>a[k]==null||typeof a[k]==='object'&&!Array.isArray(a[k]))||!['history','flags','favorites'].every(k=>a[k]==null||Array.isArray(a[k])&&a[k].every(y=>y&&typeof y==='object'))||!a.assets||!a.done||!a.dates||!a.expenses.every(e=>typeof e.date==='string'&&Number.isFinite(e.amount)))throw Error()
 if(confirm('取代這個帳號的本機資料？')){write('before',backup());for(let [k,v] of Object.entries({'personal-v5':a,wishes:x.wishes,display:x.display,custom:x.custom,settings:x.settings}))if(v!=null)write(k,v);location.reload()}}
function showPic(j){slide=(j+urls.length)%urls.length;zoom.innerHTML='<img src="'+safe(urls[slide])+'" alt="來源圖片"><div class="row">'+btn('←','prev')+btn('關閉','hide')+btn('→','next')+'</div>';if(!zoom.open)zoom.showModal()}
let down;zoom.ontouchstart=e=>down=e.touches[0].clientX;zoom.ontouchend=e=>{let d=e.changedTouches[0].clientX-down;if(Math.abs(d)>50)showPic(slide-Math.sign(d))}
function review(){modal('本機審核台','<small>糾錯資料只存本機。經核實後匯出，管理者檢查再合併到 review.json。</small>'+Object.entries(stats.candidates||{}).map(([k,v])=>link((row(k.split('/')[0])?.n||'待查')+' · '+k.split('/')[1],v)).join('')+p.flags.map((x,j)=>'<article>'+esc(x.name+' · '+x.note)+link('查證',x.source)+btn(x.approved?'撤回':'已核實','approve',j)+'</article>').join('')+btn('匯出修正','exportflags')+btn('更新紀錄','health'))}
function health(){modal('資料健康','<p>最近檢查 '+esc(stats.checked)+'</p><p>有效來源解析 '+esc(stats.success)+'</p><p>日期或規則有差異 '+stats.conflicts+' 組</p><h2>待補查</h2>'+Object.entries(stats.queue).map(([k,v])=>esc(k)+' '+v).join(' ／ ')+'<h2>補查紀錄</h2>'+(stats.repairs||[]).map(x=>'<small>'+esc(x.at)+' · 查 '+x.tried+'，符合 '+x.parsed+'，失敗 '+x.failed+'</small>').join('')+'<h2>執行紀錄</h2>'+stats.runs.slice(0,8).map(r=>'<section>'+esc(r.time)+(r.baseline?' 初始快照':'<br>淨變化　物品 '+r.delta.items+'　配圖 '+r.delta.photos+'　期別 '+r.delta.periods+'　保底 '+r.delta.pity)+'<br>失敗 '+r.failed+'</section>').join('')+'<h2>來源解析</h2>'+Object.entries(stats.sources).map(([k,v])=>'<small>'+esc(k)+' · '+(v.ok?v.rows+' 筆':'失敗')+'</small>').join('')+classic('歷史搜尋及活動抓取紀錄','intel'))}
document.addEventListener('input',e=>{if(e.target.id==='query'){q=e.target.value;limit=24;results()}else if(page===3&&$('cost')&&e.target.type==='number')cost()})
document.addEventListener('change',async e=>{let t=e.target
 if(t.id==='cat'){category=t.value;limit=24;results()}
 if(t.id==='month'&&t.value){month=t.value;selDay='';calendar()}
 if(t.id==='pool'){pool=+t.value;render()}
 if(t.id==='switch'){localStorage.setItem('radar-user',t.value);location.reload()}
 if(t.dataset.task){let a=p.tasks.find(x=>x.id===t.dataset.task);p.done[a.id]=t.checked?dateKey(a):'';save();render()}
 if(t.id==='restore'&&t.files[0])try{restore(JSON.parse(await t.files[0].text()))}catch{alert('備份格式錯誤，未還原')}
})
document.addEventListener('click',async e=>{
 let el=e.target.closest('button');if(!el)return;let [a,v]=Object.entries(el.dataset)[0]||[]
 switch(a){
 case 'go':if(v==='live')return search('當期返場');if(v==='wish'||v==='owned')return search('',v==='wish'?'願望':'已擁有');if(v==='benefits'){location.href='classic.html#benefits';return}return navigate(v)
 case 'pin':if(opts.pin==='開場秀')return search('','','開場秀');if(opts.pin==='願望清單')return search('','願望');if(opts.pin==='返場月曆')return calendar();return navigate(3)
 case 'theme':opts.theme=v;break
 case 'font':opts.font=+v;break
 case 'shortcut':opts.pin=v;break
 case 'seen':opts.seen=true;break
 case 'clear':return search()
 case 'filter':filter=v;limit=24;break
 case 'category':category=v;q='';limit=24;break
 case 'topic':newsQ=v;break
 case 'more':limit+=24;return results()
 case 'item':return detail(v)
 case 'close':current=null;return sheet.close()
 case 'zoom':return showPic(+v)
 case 'prev':return showPic(slide-1)
 case 'next':return showPic(slide+1)
 case 'hide':return zoom.close()
 case 'wish':case 'own':case 'fav':{
 let r=row(v),list=a==='wish'?wishes:a==='own'?p.owned:p.favorites
 if(has(list,r)||a==='wish'&&wanted(r)){for(let j=list.length-1;j>=0;j--)if(has([list[j]],r)||a==='wish'&&r.h.flat().includes(list[j].id))list.splice(j,1)}
 else list.push({id:a==='wish'?r.h[0]?.[0]||v:v,radar:v,name:r.n,cat:r.c})
 save();render();return detail(v)}
 case 'favs':return modal('我的最愛',cards(db.filter(r=>has(p.favorites,r))))
 case 'note':p.notes[v]=$('note').value;save();el.textContent='已儲存';return
 case 'compare':compare=[...new Set([...compare,v])].slice(-3)
 case 'versus':{let arr=await Promise.all(compare.map(i=>full(row(i)).catch(()=>null)));return modal('最近加入的三件物品',arr.map(x=>x?'<article><b>'+esc(x.name)+'</b><p>'+esc([x.cat,x.grade,x.factory,x.mode].filter(Boolean).join(' · '))+'</p>'+esc(x.skill?.join(' ／ ')||x.traits?.map(t=>t[1]+' · '+t[2]).join(' ／ ')||x.info||'未收錄性能數值')+link('查原始資料',x.sources[0])+'</article>':'請連線後重試').join('')||'請先在物品頁加入比較')}
 case 'calendar':return calendar()
 case 'date':selDay=v;return calendar()
 case 'rule':pool=+v;navigate(3);scrollTo(0,0);return
 case 'plan':{let ev=core.events[v],j=core.rules.findIndex(r=>r.mode===ev.mode&&r.name===ev.name&&r.asOf===ev.start);if(j<0)return modal('此期保底尚未核實','<p>可另外查閱同類歷史區間，不套用至這次活動。</p>'+link('活動原文',core.sources[ev.source].url)+btn('查看歷史規則','go',3));pool=j;navigate(3);scrollTo(0,0);return}
 case 'batch':{let n=core.rules[pool].hi-num('stock')-num('spent');$('discount').value=((n>=45?92:n>=27?95:n>=9?96:100)*(p.dates.crown>=day()?.9:1)).toFixed(1);return cost()}
 case 'progress':if($('cost').textContent.startsWith('請'))return;p.plans[pool]={spent:num('spent'),stock:num('stock'),discount:num('discount')};opts.rate=num('rate');opts.fx=$('fx').value;save();el.textContent='已儲存';return
 case 'edit':return edit(v)
 case 'taskSave':{let title=$('taskName').value.trim();if(!title)return;let t=p.tasks.find(t=>t.id===v);if(!t){t={id:uid()};p.tasks.push(t)}if(t.cycle!==$('cycle').value)delete p.done[t.id];Object.assign(t,{title,cycle:$('cycle').value,until:$('until').value});sheet.close();break}
 case 'delete':p.tasks=p.tasks.filter(t=>t.id!==v);delete p.done[v];sheet.close();break
 case 'up':{let j=p.tasks.findIndex(t=>t.id===v);if(j>0)p.tasks.splice(j-1,0,...p.tasks.splice(j,1));break}
 case 'adduser':{let name=prompt('新帳號暱稱（不用 QQ 登入資料）')?.trim();if(!name)return;let id=uid()+':';accounts[id]=name.slice(0,24);localStorage.setItem('radar-list',JSON.stringify(accounts));localStorage.setItem('radar-user',id);location.reload();return}
 case 'assets':{
 let x={};for(let k of ['diamond','gold','point','dress','rank','budget','year']){if(!$(k).value)continue;if(k==='rank'){x.rank=$(k).value;continue}if(num(k)<0||!Number.isSafeInteger(num(k)))return alert('請填非負整數');x[k]=num(k)}
 p.budget=x.budget??null;p.year=x.year??null;delete x.budget;delete x.year;p.assets=x;p.dates.crown=$('crown').value;p.assetAt=day();p.history=[{...x,date:day()},...p.history].slice(0,365);write('settings',{...read('settings',{}),dress:x.dress});break}
 case 'paste':try{let obj=JSON.parse(prompt('貼上經確認的 RadarSync JSON'));for(let [k,n] of Object.entries({鑽石:'diamond',點券:'point',金幣:'gold',著裝度:'dress'}))if(Number.isSafeInteger(obj[k])&&obj[k]>=0)$(n).value=obj[k]}catch{alert('無法讀取資產')}return
 case 'backup':return download(backup(),'Radar-private-'+day()+'.json')
 case 'undo':try{restore(read('before',{}))}catch{alert('尚無可還原快照')}return
 case 'health':return health()
 case 'fix':{let note=prompt('說明錯誤和建議修正內容');if(!note)return;let source=prompt('佐證原文網址');if(!/^https:\/\//.test(source||''))return;let r=row(v);p.flags.push({scope:'cn-mobile',name:r.n,cat:r.c,source,note,image:prompt('已核對圖片網址（可略過）')||'',approved:false});save();return review()}
 case 'review':return review()
 case 'approve':p.flags[v].approved=!p.flags[v].approved;save();return review()
 case 'exportflags':return download(p.flags.filter(x=>x.approved),'review.json')
 case 'reload':navigator.serviceWorker?.getRegistration().then(r=>r?.update()).catch(()=>{});location.reload();return
 default:return
 }
 save();render()
})
document.addEventListener('load',e=>{if(e.target.tagName==='IMG')e.target.classList.add('ready')},true)
document.addEventListener('error',async e=>{let im=e.target;if(im.tagName!=='IMG')return;let id=im.dataset.pic
 if(id)try{let x=await full(row(id)),j=x.images.indexOf(im.src);if(j>=0&&x.images[j+1]){im.src=x.images[j+1];return}}catch{}
 im.replaceWith(document.createTextNode('外觀無法載入 · 查來源'))
},true)
async function boot(){
 try{
 ;[core,stats]=await Promise.all([get('core.json'),get('status.json')]);if(core.version!==9)throw Error()
 for(let e of Object.values(core.events))if(e.id.startsWith('record-')&&e.pity)core.rules.push({name:e.name,mode:e.mode,unit:e.unit,lo:e.pity,hi:e.pity,source:e.source,note:e.notes,price:e.price,asOf:e.start,confirmed:true,eventOnly:!e.price})
 core.rules.unshift({name:'冰之圆舞曲',mode:'鴻運寶箱',unit:'鴻運寶箱',price:25,lo:179,hi:179,confirmed:true,asOf:'2021-12-11',note:'該次全套最多 179 箱，不適用於後續活動。',source:'old2021ice'})
 db=await get('search.json');if(db.length<1200||db.some(x=>x.h.flat().some(i=>!core.events[i])))throw Error()
 if(read('snapDay')!==day()){write('before',backup());write('snapDay',day())}
 render();let today=day();let tick=()=>{if(today!==day()){today=day();render()}};setInterval(tick,30000);document.addEventListener('visibilitychange',tick)
 window.ononline=window.onoffline=()=>{$('hint').textContent=navigator.onLine?'':'離線瀏覽'}
 if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(r=>r.update()).catch(()=>{})
 }catch(e){console.error(e);screenEl.innerHTML='資料暫時無法讀取。'+btn('重試','reload')+classic('開啟原工具','home')}
}
boot()
