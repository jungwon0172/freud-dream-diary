/* 모든 쪽에서 쓰는 기능: 화면 설정, 쿠키 선택, 저장, 공유, 쉬운 말 풀이, 음성 입력 */
(function(){
  var doc=document, root=doc.body.dataset.root||'', html=doc.documentElement;
  function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
  function set(k,v){try{localStorage.setItem(k,v);return true}catch(e){return false}}
  function list(k){try{var a=JSON.parse(get(k)||'[]');return Array.isArray(a)?a:[]}catch(e){return []}}
  function $(id){return doc.getElementById(id)}
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  function today(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
  var tt;
  function toast(msg,label,fn){
    var t=$('toast'); if(t) t.remove();
    t=doc.createElement('div'); t.id='toast'; t.setAttribute('role','status');
    var s=doc.createElement('span'); s.textContent=msg; t.appendChild(s);
    if(label){var b=doc.createElement('button');b.type='button';b.textContent=label;b.onclick=function(){t.remove();fn()};t.appendChild(b)}
    doc.body.appendChild(t); clearTimeout(tt); tt=setTimeout(function(){t.remove()},label?9000:3000);
  }
  function download(name,data,type){
    var b=data instanceof Blob?data:new Blob([data],{type:type||'text/plain;charset=utf-8'}),a=doc.createElement('a');
    a.href=URL.createObjectURL(b);a.download=name;doc.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},4000);
  }
  /* 화면 설정 */
  var bd=$('t-dark'),bb=$('t-big');
  function paint(){bd.setAttribute('aria-pressed',html.dataset.theme==='dark');bb.setAttribute('aria-pressed',html.hasAttribute('data-big'));
    doc.querySelector('meta[name=theme-color]').content=html.dataset.theme==='dark'?'#1b1a18':'#e4d9bd'}
  bd.setAttribute('aria-label','어두운 화면');bb.setAttribute('aria-label','큰 글씨');
  bd.onclick=function(){html.dataset.theme=html.dataset.theme==='dark'?'light':'dark';set('freud.theme',html.dataset.theme);paint()};
  bb.onclick=function(){var on=!html.hasAttribute('data-big');if(on)html.setAttribute('data-big','1');else html.removeAttribute('data-big');set('freud.big',on?'1':'0');paint()};
  paint();
  /* 쿠키 선택 */
  var CK='freud-dream-cookie-consent';
  function cookie(){
    if($('cc'))return;
    var d=doc.createElement('div');d.id='cc';d.setAttribute('role','region');d.setAttribute('aria-label','쿠키 선택');
    d.innerHTML='<div class="in"><p>광고를 보여 드리는 데 쿠키를 씁니다. \'필수만\'을 고르면 광고를 불러오지 않습니다. <a href="'+root+'privacy.html">자세히</a></p><div class="b"><button type="button" class="btn small ghost" data-c="essential">필수만 허용</button><button type="button" class="btn small ghost" data-c="all">모두 허용</button></div></div>';
    d.onclick=function(e){var c=e.target.dataset.c;if(!c)return;var before=get(CK);set(CK,c);d.remove();if(before&&before!==c||c==='essential'&&window.adsbygoogle)location.reload();else toast('선택을 저장했습니다.')};
    doc.body.appendChild(d);
  }
  if(!get(CK))cookie();
  $('cc-open').onclick=cookie;
  /* 저장과 최근 본 글 */
  var SV='freud.saved',RC='freud.recent';
  doc.querySelectorAll('[data-save]').forEach(function(b){
    var u=b.dataset.save,t=b.dataset.title;
    set(RC,JSON.stringify([{u:u,t:t}].concat(list(RC).filter(function(x){return x.u!==u})).slice(0,12)));
    function show(){var on=list(SV).some(function(x){return x.u===u});b.setAttribute('aria-pressed',on);b.textContent=on?'★ 저장됨':'☆ 저장'}
    b.onclick=function(){var a=list(SV),on=a.some(function(x){return x.u===u});a=on?a.filter(function(x){return x.u!==u}):[{u:u,t:t}].concat(a);
      if(set(SV,JSON.stringify(a)))toast(on?'보관함에서 뺐습니다.':'내 보관함에 담았습니다.');else toast('이 브라우저에서는 저장할 수 없습니다.');show()};
    show();
  });
  var ok=/^(dream|scene|read|theory)\/[\w-]+\.html$/;
  function links(k){return list(k).filter(function(x){return x&&ok.test(x.u)})}
  if($('sv-list')){
    var draw=function(){
      $('sv-list').innerHTML=links(SV).map(function(x){return '<a href="'+x.u+'">'+esc(x.t)+'</a>'}).join('')||'<p class="empty-state">아직 저장한 글이 없습니다. 글 위쪽의 ☆ 저장을 눌러 보세요.</p>';
      $('rc-list').innerHTML=links(RC).map(function(x){return '<a href="'+x.u+'">'+esc(x.t)+'</a>'}).join('')||'<p class="empty-state">최근 본 글이 없습니다.</p>'};
    draw();$('rc-clear').onclick=function(){set(RC,'[]');draw()};
  }
  if($('recent')&&links(RC).length){$('recent').hidden=false;$('recent-list').innerHTML=links(RC).slice(0,6).map(function(x){return '<a class="chip" href="'+x.u+'">'+esc(x.t)+'</a>'}).join('')}
  /* 공유 */
  function share(title){
    var u=location.href.split(/[?#]/)[0];
    if(navigator.share)navigator.share({title:title||doc.title,url:u}).catch(function(){});
    else if(navigator.clipboard)navigator.clipboard.writeText(u).then(function(){toast('주소를 복사했습니다.')},function(){toast('주소창의 주소를 복사해 주세요.')});
    else toast('주소창의 주소를 복사해 주세요.');
  }
  doc.querySelectorAll('[data-share]').forEach(function(b){b.onclick=function(){share()}});
  /* 결과 카드 그림 */
  function wrapText(c,t,x,y,w,lh,max){
    var line='',n=0;
    for(var i=0;i<t.length;i++){
      if(c.measureText(line+t[i]).width>w){
        if(n===max-1){c.fillText(line.replace(/.$/,'…'),x,y);return y+lh}
        var k=line.lastIndexOf(' ');
        if(k>line.length*.55){var rest=line.slice(k+1);c.fillText(line.slice(0,k),x,y);line=rest}else{c.fillText(line,x,y);line=''}
        y+=lh;n++;
      }
      line+=t[i];
    }
    c.fillText(line,x,y);return y+lh;
  }
  function card(o,done){
    var go=function(){
      var v=doc.createElement('canvas');v.width=1080;v.height=1350;var c=v.getContext('2d');
      c.fillStyle='#e4d9bd';c.fillRect(0,0,1080,1350);c.strokeStyle='#a1802f';c.lineWidth=3;c.strokeRect(44,44,992,1262);
      c.strokeStyle='#6e2a33';c.lineWidth=5;c.beginPath();c.moveTo(110,200);for(var x=0;x<860;x+=8)c.lineTo(110+x,200+Math.sin(x/62)*22*(1-x/1100));c.stroke();
      c.fillStyle='#694e10';c.font='700 32px "Gowun Batang",serif';c.fillText(o.top||'꿈해몽',110,140);
      c.fillStyle='#23211d';c.font='700 76px "Gowun Batang",serif';var y=wrapText(c,o.title,110,340,860,98,3);
      y+=20;(o.lines||[]).forEach(function(l){
        if(y>1130)return;
        c.fillStyle='#6e2a33';c.font='700 34px "Gowun Batang",serif';c.fillText(l[0],110,y+20);
        c.fillStyle='#23211d';c.font='400 40px "Gowun Batang",serif';y=wrapText(c,l[1],110,y+78,860,58,4)+22});
      c.fillStyle='#4a453c';c.font='400 30px "Gowun Batang",serif';c.fillText('프로이트 꿈해몽  freud-dream-diary.vercel.app',110,1250);
      v.toBlob(function(b){
        if(!b){toast('그림을 만들지 못했습니다.');return}
        var f;try{f=new File([b],'dream-card.png',{type:'image/png'})}catch(e){}
        if(f&&navigator.canShare&&navigator.canShare({files:[f]})&&/Mobi|Android|iPhone/.test(navigator.userAgent))navigator.share({files:[f]}).catch(function(e){if(e.name!=='AbortError')download('꿈해몽-카드.png',b)});
        else{download('꿈해몽-카드.png',b);toast('카드 그림을 내려받았습니다.')}
        if(done)done();
      },'image/png');
    };
    if(doc.fonts&&doc.fonts.load)Promise.all([doc.fonts.load('700 40px "Gowun Batang"',o.title+(o.top||'')+(o.lines||[]).map(function(l){return l[0]}).join('')),doc.fonts.load('400 40px "Gowun Batang"','프로이트 꿈해몽…-.'+(o.lines||[]).map(function(l){return l[1]}).join(''))]).then(go,go);else go();
  }
  /* 쉬운 말 풀이 */
  var T=null,pop=null;
  function closePop(){if(pop){pop.remove();pop=null}}
  doc.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('.gl');
    if(!b){if(pop&&!pop.contains(e.target))closePop();return}
    var show=function(){closePop();var x=T[b.dataset.t];if(!x)return;pop=doc.createElement('div');pop.className='gl-pop';pop.setAttribute('role','status');pop.innerHTML='<b>'+esc(x[0])+'</b><br>'+esc(x[1])+' <a href="'+root+x[2]+'">자세히</a>';
      doc.body.appendChild(pop);var r=b.getBoundingClientRect();pop.style.top=(r.bottom+scrollY+8)+'px';pop.style.left=Math.max(16,Math.min(r.left,innerWidth-pop.offsetWidth-16))+'px'};
    if(T)show();else fetch(root+'assets/terms.json').then(function(r){return r.json()}).then(function(j){T=j;show()}).catch(function(){location.href=root+'glossary.html#'+b.dataset.t});
  });
  doc.addEventListener('keydown',function(e){if(e.key==='Escape')closePop()});
  /* 음성 입력 */
  function mic(btn,input,done){
    var S=window.SpeechRecognition||window.webkitSpeechRecognition;if(!S||!btn)return false;
    btn.hidden=false;var on=null,label=btn.textContent;
    btn.onclick=function(){
      if(on){on.stop();return}
      var r=new S();r.lang='ko-KR';r.interimResults=false;r.continuous=input.tagName==='TEXTAREA';on=r;btn.textContent='듣는 중, 누르면 끝';btn.classList.add('rec');
      r.onresult=function(e){for(var i=e.resultIndex;i<e.results.length;i++)if(e.results[i].isFinal)input.value=(input.value?input.value+' ':'')+e.results[i][0].transcript.trim();input.dispatchEvent(new Event('input'))};
      r.onerror=function(e){toast(e.error==='not-allowed'?'마이크 사용이 막혀 있습니다. 브라우저 설정에서 허용해 주세요.':'소리를 알아듣지 못했습니다. 다시 눌러 주세요.')};
      r.onend=function(){on=null;btn.textContent=label;btn.classList.remove('rec');if(done)done()};
      try{r.start()}catch(e){on=null}
    };
    return true;
  }
  window.Site={get:get,set:set,esc:esc,today:today,toast:toast,download:download,card:card,mic:mic,share:share,root:root,$:$};
  /* 태몽, 악몽, 개인정보 쪽의 작은 기능 */
  function saveDream(text,tags,msg,emo){var K='freud-dream-entries-v1',a=list(K);a.unshift({id:'d'+Date.now().toString(36)+Math.random().toString(36).slice(2,7),createdAt:new Date().toISOString(),date:today(),text:text,tags:tags,emotion:emo||''});$(msg).textContent=set(K,JSON.stringify(a))?'꿈 일기에 저장했습니다.':'이 브라우저에서는 저장할 수 없습니다.'}
  if($('tm-filter'))$('tm-filter').onclick=function(e){var b=e.target.closest('button');if(!b)return;this.querySelectorAll('button').forEach(function(x){x.classList.toggle('active',x===b);x.setAttribute('aria-pressed',x===b)});doc.querySelectorAll('.tm').forEach(function(x){x.hidden=!!b.dataset.f&&x.dataset.k!==b.dataset.f})};
  if($('tm-save')){
    var tv=function(){var t=$('tm-text').value.trim();if(!t){$('tm-msg').textContent='장면을 먼저 적어 주세요.';$('tm-text').focus();return null}return {w:$('tm-who').value.trim(),t:t}};
    $('tm-save').onclick=function(){var v=tv();if(v)saveDream('[태몽] '+(v.w?v.w+'의 꿈. ':'')+v.t,['태몽'],'tm-msg','기쁨')};
    $('tm-card').onclick=function(){var v=tv();if(v)card({top:'우리 아이 태몽',title:v.w?v.w+'의 꿈':'태몽',lines:[['장면',v.t],['적은 날',today().replace(/-/g,'. ')]]})};
  }
  if($('rw-save'))$('rw-save').onclick=function(){var t=$('rw').value.trim();if(!t){$('rw-msg').textContent='바꾼 결말을 먼저 적어 주세요.';return}saveDream('[바꾼 결말] '+t,['악몽'],'rw-msg','')};
  if($('breath')){var bt;$('breath').onclick=function(){clearInterval(bt);var s=0,m=$('breath-msg'),b=this;function f(){if(s>=60){clearInterval(bt);m.textContent='잘하셨어요. 천천히 눈을 감아 보세요.';b.textContent='한 번 더';return}var p=s%10;if(p===0)m.textContent='코로 들이쉬세요';if(p===4)m.textContent='입으로 길게 내쉬세요';s++}f();bt=setInterval(f,1000)}}
  if($('wipe')){var armed=0;$('wipe').onclick=function(){if(Date.now()-armed>6000){armed=Date.now();$('wipe-msg').textContent='꿈 일기까지 모두 지워집니다. 정말 지우려면 한 번 더 눌러 주세요.';return}
    try{Object.keys(localStorage).filter(function(k){return /^freud[.-]/.test(k)}).forEach(function(k){localStorage.removeItem(k)})}catch(e){}$('wipe-msg').textContent='모두 지웠습니다.';armed=0}}
  if('serviceWorker' in navigator&&location.protocol==='https:')addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})});
})();
