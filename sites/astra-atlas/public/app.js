const $=x=>document.getElementById(x);
const icons={info:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M12 11v6 M12 7h.1',down:'M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5',search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6',list:'M4 5h1m4 0h12M4 12h1m4 0h12M4 19h1m4 0h12',grid:'M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z',save:'M5 4q0-1 1-1h12q1 0 1 1v17l-7-5-7 5Z',x:'M5 5l14 14M5 19 19 5',official:'M12 2l8 4v6q0 6-8 10-8-4-8-10V6ZM8 11l3 3 5-5',user:'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 7 0 1 1 16 0',world:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20',lab:'M8 3h8M10 3v7L3 20q0 1 2 1h14q2 0 2-1L14 10V3M7 15h10'};
const icon=n=>'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+icons[n]+'"/></svg>';
function hero(){
 const ctx=$('art').getContext('2d'),pi=Math.PI;
 ctx.scale(2,2);ctx.translate(402,154);ctx.rotate(-.22);
 for(let i=0;i<154;i++){
 const a=i/154*2*pi;ctx.beginPath();
 for(let j=0;j<=360;j++){
 const t=j/360*2*pi, k=1.12+.27*Math.cos(3*t+a),x=k*206*Math.cos(t)+45*Math.sin(2*t+a),y=k*106*Math.sin(t)+67*Math.cos(2*t+a);
 ctx.lineTo(x,y)}
 ctx.closePath();ctx.lineWidth=.85;ctx.strokeStyle='rgba(29,65,245,'+(.24+.25*(Math.cos(a)+1))+')';ctx.stroke()
 }
}
hero();$('mag').innerHTML=icon('search');$('about').innerHTML=icon('info');$('export').insertAdjacentHTML('afterbegin',icon('down'));$('list').innerHTML=icon('list');$('grid').innerHTML=icon('grid');$('close').innerHTML=icon('x');
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const link=(u,t)=>'<a target="_blank" rel="noopener noreferrer" href="'+esc(u)+'">'+esc(t)+'</a>';
let data,all,tab=0,cat='全部',page=1,grid=false,found=[],saved=new Set(),timer;
try{saved=new Set(JSON.parse(localStorage.getItem('atlasSaved')||'[]'))}catch{}
const limit=12;
const tags=['影音创作','3D 仿真','互动游戏','网页设计','编程开发','智能体','科学教育','视觉设计','模型对比','综合创作'];
const colors=[['#f3ecff','#7040ab'],['#e7f2ff','#205ca9'],['#dbf6ec','#157456'],['#fff1d6','#995311'],['#e5edff','#3457c4'],['#ffedf3','#ab3764'],['#e2f5f7','#176970'],['#ffeded','#ab4243'],['#f0f0f8','#5a567f'],['#f3f2ee','#685e41']];
function badge(x){let [bg,fg]=colors[(tags.indexOf(x)+10)%10];return '<span class="badge" style="--bg:'+bg+';--fg:'+fg+'">'+x+'</span>'}
function src(x){return '<span class="type">'+icon(x.startsWith('官方')?'official':x=='作者项目'?'user':x=='本站实验'?'lab':'world')+x+'</span>'}
const playMark='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4q0-2 2-1l13 8q1.5 1 0 2L8 21q-2 1-2-1Z"/></svg>';
function thumb(o){
 const img=o.img.endsWith('webp')?o.img:['tennis','ocean','car','bath'].includes(o.img)?o.img+'.svg':'v'+(all.indexOf(o)%10)+'.svg';
 if(!o.video)return '<img class="thumb" alt="" src="'+img+'">';
 const time=o.seconds?'<small>'+Math.floor(o.seconds/60)+':'+String(o.seconds%60).padStart(2,'0')+'</small>':'';
 return '<button class="thumb playable" aria-label="播放 '+esc(o.t)+'"><img loading="lazy" alt="" data-fallback="'+img+'" src="'+esc(o.cover||img)+'"><span>'+playMark+'</span>'+time+'</button>';
}
$('items').addEventListener('error',e=>{
 const img=e.target;
 if(img.dataset?.fallback){const src=img.dataset.fallback;delete img.dataset.fallback;img.src=src}
},true);
function stopVideo(){
 const v=$('movie');
 if(v){v.onerror=null;v.pause();v.removeAttribute('src');v.load()}
 $('tweet')?.remove();
}
$('modal').addEventListener('close',()=>{if(!$('modal').open)stopVideo()});
function startVideo(o){
 const box=$('screen'),v=$('movie'),notice=$('playnotice');
 const x=/^x\d+$/.test(o.id);
 const alt=$('alternate');
 function embed(){
  stopVideo();
  box.innerHTML='<iframe id="tweet" title="X 原帖播放器" allowfullscreen allow="autoplay; fullscreen; picture-in-picture" src="https://platform.twitter.com/embed/Tweet.html?dnt=true&amp;lang=zh-cn&amp;id='+o.id.slice(1)+'"></iframe>';
  notice.textContent='请点击原帖里的播放键。如果没有显示，请打开原帖。';
  alt.textContent='重试视频';alt.onclick=()=>detail(o);
 }
 if(x){alt.hidden=false;alt.onclick=embed}
 function unavailable(){
  if(!v.isConnected)return;
  if(x){embed();return}
  notice.textContent='视频暂时无法载入，请重试或访问作品来源。';
  alt.hidden=false;alt.textContent='重试视频';alt.onclick=()=>detail(o);
 }
 v.onerror=unavailable;
 v.onplaying=()=>{notice.textContent=o.clip||''};
 v.onwaiting=()=>{notice.textContent='正在缓冲…'};
 v.src=o.video;
 const result=v.play();
 if(result)result.catch(e=>{
  if(!v.isConnected||!v.hasAttribute('src')||e.name==='AbortError')return;
  if(e.name==='NotAllowedError')notice.textContent='浏览器暂停了自动播放，请点击视频内的播放键。';
  else unavailable()
 });
}
function player(o){
 if(!o.video)return '';
 const via=o.s==='社区索引'?'打开 X 原帖':o.s==='本站实验'?'高清原片':'作品来源';
 const target=o.s==='本站实验'?o.links[0][1]:o.url;
 return '<div class="mediahead"><b>'+esc(o.a)+'</b>'+link(target,via)+'<button hidden id="alternate">原帖播放器</button></div><div id="screen"><video id="movie" controls playsinline preload="none" aria-label="'+esc(o.t)+'"></video></div><div id="playnotice" role="status">正在加载视频…</div>';
}
function base(){return tab==2?all.filter(x=>saved.has(x.id)):data[tab]}
let videoOnly=false;
function reset(t=tab){videoOnly=false;tab=t;cat='全部';page=1;$('q').value='';$('source').innerHTML='<option value="">全部来源</option>'+[...new Set(base().map(x=>x.s))].map(s=>'<option>'+s+'</option>').join('');$('q').placeholder=['搜索范例、作者或关键词','搜索文档、文章或作者','搜索收藏'][tab];document.querySelectorAll('nav button').forEach((b,i)=>b.classList.toggle('on',i===t));$('heading').textContent=['范例清单','资料索引','我的收藏'][t];render()}
function render(){
 const arr=base(),cats=[...new Set(arr.map(x=>x.c))];if(tab===0)cats.sort((a,b)=>tags.indexOf(a)-tags.indexOf(b));
 $('fav').textContent=saved.size||'';$('chips').innerHTML=['全部',...cats].map(c=>'<button class="'+(cat==c?'on':'')+'" aria-pressed="'+(c==cat)+'" data-cat="'+c+'">'+c+'</button>').join('');
 const query=$('q').value.trim().toLowerCase().split(/\s+/),source=$('source').value;
 const matches=arr.filter(x=>(cat=='全部'||x.c==cat)&&(!source||source==x.s)&&query.every(k=>[x.t,x.d,x.a,x.s,x.c,x.n,x.en].join(' ').toLowerCase().includes(k)));
 const filter=$('videoOnly');
 filter.hidden=tab===1;
 filter.setAttribute('aria-pressed',String(videoOnly));
 filter.innerHTML=playMark+' 只看视频 · '+matches.filter(o=>o.video).length;
 found=videoOnly?matches.filter(o=>o.video):matches;
 const pages=Math.ceil(found.length/limit);page=Math.max(1,Math.min(page,pages));$('total').textContent=found.length;
 $('items').className=grid?'grid':'';$('grid').classList.toggle('on',grid);$('list').classList.toggle('on',!grid);
 $('items').innerHTML=!found.length?'<div class="empty">'+(tab==2&&!arr.length?'还没有收藏，点击条目旁的书签即可保存。':'没有找到匹配的条目。')+'<br><button id="again">'+(tab===2&&!arr.length?'浏览范例':'清除筛选')+'</button></div>':(grid?'':'<div class="row thead"><span>'+(tab==1?'资料':'作品')+'与简介</span><span>分类</span><span>作者 / 机构</span><span>来源</span><span>收藏</span></div>')+found.slice((page-1)*limit,page*limit).map(o=>'<article class="row" data-id="'+o.id+'"><div class="intro">'+thumb(o)+'<div class="desc"><button class="name" title="'+esc(o.t)+'">'+esc(o.t)+'</button><p>'+esc(o.d)+'</p></div></div><div>'+badge(o.c)+'</div><span class="author" title="'+esc(o.a)+'">'+esc(o.a)+'</span>'+src(o.early?"发布前帖":o.s)+'<button class="save '+(saved.has(o.id)?'saved':'')+'" aria-pressed="'+saved.has(o.id)+'" aria-label="收藏 '+esc(o.t)+'">'+icon('save')+'</button></article>').join('');
 const btn=(n,t,off)=>'<button data-page="'+n+'" class="'+(n==page?'on':'')+'" '+(off?'disabled':'')+'>'+t+'</button>';
 let pg='';for(let i=1;i<=pages;i++){if(i===1||i===pages||Math.abs(page-i)<=1)pg+=btn(i,i,false);else if(i===page-2||i===page+2)pg+='<span>…</span>'}
 $('pages').innerHTML=pages>1?btn(page-1,'上页',page==1)+pg+btn(page+1,'下页',page==pages):'';
 $('export').disabled=!found.length;
}
function toast(s){$('toast').textContent=s;$('toast').style.display='block';clearTimeout(timer);timer=setTimeout(()=>$('toast').style.display='none',1850)}
function save(o){if(saved.has(o.id))saved.delete(o.id);else saved.add(o.id);try{localStorage.setItem('atlasSaved',JSON.stringify([...saved]))}catch{toast('浏览器限制存储，收藏仅在本次有效')}render()}
function modal(html){stopVideo();$('modal').classList.remove('cinema');$('details').innerHTML=html;if(!$('modal').open)$('modal').showModal();$('modal').scrollTop=0}
function detail(o){
 const x=o.s=='社区索引',isref=data[1].includes(o);
 modal(player(o)+'<div class="meta">'+badge(o.c)+src(o.s)+'</div><h2>'+esc(o.t)+'</h2><div class="meta">'+esc(o.a)+'　'+o.date+'</div><p>'+esc(o.d)+'</p>'+(o.n?'<p class="note">'+esc(o.n)+'</p>':'')+(x?'<p>'+(o.early?'此帖早于正式发布，可能涉及抢先体验，具体版本待核实。':'')+'依据 Flowith 索引整理，未经独立复现。原帖可能需要登录 X。</p>':'')+'<div class="btns">'+link(o.url,x?'查看原帖':isref?'阅读资料':o.s=='官方演示'?'官方演示':o.url.includes('github.com')?'查看仓库':'打开作品')+o.links.map(l=>link(l[1],l[0])).join('')+'<button id="dialogsave">'+(saved.has(o.id)?'取消收藏':'加入收藏')+'</button></div>');
 if(o.video){$('modal').classList.add('cinema');startVideo(o)}
 $('dialogsave').onclick=()=>{save(o);$('dialogsave').textContent=saved.has(o.id)?'取消收藏':'加入收藏'}
}
function about(){modal('<h2>关于这份清单</h2><p>资料截于 2026 年 12 月 12 日。GPT-6.3 Astra 的 API 标识为 <b>gpt-6.3-astra</b>。多媒体项目可能借助代码、绘图、渲染或编辑工具完成。模型页列出的直接输出为文本。</p><p><b>官方演示</b> 来自 OpenAI 发布页，按任务拆分。<b>作者项目</b> 根据项目页或仓库作者声明归类。<b>本站实验</b> 是 zhanglunet 的五部作品，模型版本未独立核验。</p><p><b>社区索引</b> 依据 '+link('https://github.com/flowith-ai/awesome-gpt-6.3-astra','Flowith 开放数据（CC0）')+' 中的原帖摘录筛选，排除标记待审、链接损坏和未提及 6.3 的记录。部分标题沿用原文。以帖子计数，同一作品可能有多个帖子。未逐项验证模型或复现结果。</p><p>资料索引包含官方文档、独立评测、项目合集与工具。社区视频与封面由原平台提供，版权归原作者。播放受来源平台和网络可用性影响。其余封面包含分类插画及本站视频截帧。收藏保存在当前浏览器。导出包含当前筛选的所有页。</p><div class="btns">'+link('https://developers.openai.com/api/docs/models/gpt-6.3-astra','模型文档')+link('https://github.com/zhanglunet/gpt-6-3-playground','实验仓库')+'</div>')}
$('close').onclick=()=>$('modal').close();$('modal').onclick=e=>{if(e.target===$('modal')){let r=$('modal').getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('modal').close()}};
$('about').onclick=$('method').onclick=about;
function start(d){
 data=d;all=data.flat();$('stats').innerHTML='<span><b>'+data[0].length+'</b> 条范例</span><i></i><span><b>'+data[1].length+'</b> 份资料</span><i></i><span><b>'+tags.length+'</b> 个领域</span>';
 document.querySelector('nav').onclick=e=>{if(e.target.closest('button'))reset(+e.target.closest('button').dataset.tab)};
 $('videoOnly').onclick=()=>{videoOnly=!videoOnly;page=1;render()};
 $('q').oninput=$('source').onchange=()=>{page=1;render()};
 $('chips').onclick=e=>{if(e.target.dataset.cat){cat=e.target.dataset.cat;page=1;render()}};
 $('grid').onclick=()=>{grid=true;render()};$('list').onclick=()=>{grid=false;render()};
 $('pages').onclick=e=>{if(e.target.dataset.page){page=+e.target.dataset.page;render();$('catalog').scrollIntoView()}};
 $('items').onclick=e=>{if(e.target.id==='again')return reset(tab==2&&!base().length?0:tab);let el=e.target.closest('article');if(!el)return;let o=all.find(x=>x.id===el.dataset.id);if(e.target.closest('.save')){save(o);toast(saved.has(o.id)?'已加入收藏':'已取消收藏')}else detail(o)};
 document.onkeydown=e=>{if(e.key=='/'&&!$('modal').open&&document.activeElement!==$('q')){e.preventDefault();$('q').focus()}};
 $('export').onclick=()=>{let rows=[['名称','分类','作者','来源','简介','日期','原始链接','补充链接','说明'],...found.map(o=>[o.t,o.c,o.a,o.s,o.d,o.date,o.url,o.links.map(l=>l[1]).join(' '),(o.early?'早于正式发布，版本待核实。':'')+o.n])];
 const csv=rows.map(r=>r.map(v=>'"'+(/^[=+@\-\t\r]/.test(v)?"'":"")+v.replaceAll('"','""')+'"').join(',')).join('\r\n');
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8;'}));a.download='Astra-'+$('heading').textContent+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000);toast('已导出 '+found.length+' 条记录')};
 reset()
}
fetch('data.json').then(r=>r.json()).then(start).catch(()=>{$('items').textContent='清单载入失败，请刷新重试。'})
