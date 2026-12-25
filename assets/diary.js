(function(){
  var $=Site.$,esc=Site.esc,J=DreamJournal,cur=new Date(),sel=null,editing=null;
  var TAGS=['아는 사람','낯선 사람','가족','어린 시절 장소','추락/쫓김','시험/과제','반복되는 꿈','죽음/이별','동물','물/바다','집/건물','돈/물건'];
  $('storage-notice').hidden=!J.isMemoryFallback();$('f-date').value=Site.today();
  function tagRow(on){on=on||[];$('tag-row').innerHTML=TAGS.concat(on.filter(function(t){return TAGS.indexOf(t)<0})).map(function(t){return '<button type="button" class="chip" data-tag="'+esc(t)+'" aria-pressed="'+(on.indexOf(t)>-1)+'">'+esc(t.replace('/',' · '))+'</button>'}).join('')}
  tagRow();
  $('tag-row').onclick=function(e){var b=e.target.closest('button');if(b)b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')!=='true')};
  function tags(){return [].slice.call($('tag-row').querySelectorAll('[aria-pressed=true]')).map(function(b){return b.dataset.tag})}
  var DR=(window.DREAMS||[]).filter(function(d){return d.s});
  function guess(t){t=t.replace(/\s/g,'');return DR.filter(function(d){return d.k.some(function(k){k=k.replace(/\s/g,'');return k.length>1&&t.indexOf(k)>-1})||d.k.some(function(k){return k.length===1&&new RegExp('(^|[^가-힣])'+k+'(이|가|을|를|은|는|에|꿈|$)').test(t)})}).slice(0,3)}
  function links(t){var g=guess(t);return g.length?'가까운 풀이: '+g.map(function(d){return '<a href="'+d.u+'">'+esc(d.t)+'</a>'}).join(' · '):''}
  $('f-text').addEventListener('input',function(){$('f-hint').innerHTML=links(this.value)});
  function pad(n){return ('0'+n).slice(-2)}
  function month(){return cur.getFullYear()+'-'+pad(cur.getMonth()+1)}
  function count(a,f){var m={};a.forEach(function(e){[].concat(f(e)||[]).forEach(function(k){if(k)m[k]=(m[k]||0)+1})});return Object.keys(m).map(function(k){return [k,m[k]]}).sort(function(x,y){return y[1]-x[1]})}
  function bars(a,c){var mx=a.length?a[0][1]:1;return a.slice(0,6).map(function(x){return '<div class="bar '+c+'"><span>'+esc(x[0])+'</span><i style="width:'+Math.round(x[1]/mx*100)+'%"></i><span>'+x[1]+'번</span></div>'}).join('')}
  function calendar(){
    var y=cur.getFullYear(),m=cur.getMonth(),has={},h='';J.all().forEach(function(e){has[e.date]=1});$('cal-label').textContent=y+'년 '+(m+1)+'월';
    '일월화수목금토'.split('').forEach(function(d){h+='<span class="cal-cell dow">'+d+'</span>'});
    for(var i=new Date(y,m,1).getDay();i>0;i--)h+='<span></span>';
    for(var d=1,n=new Date(y,m+1,0).getDate();d<=n;d++){var iso=y+'-'+pad(m+1)+'-'+pad(d);h+='<button type="button" class="cal-cell'+(has[iso]?' has':'')+(iso===Site.today()?' today':'')+'" data-date="'+iso+'" aria-pressed="'+(sel===iso)+'" aria-label="'+(m+1)+'월 '+d+'일'+(has[iso]?', 기록 있음':'')+'">'+d+'</button>'}
    $('cal-grid').innerHTML=h;report();
  }
  function report(){
    var all=J.all(),a=all.filter(function(e){return (e.date||'').slice(0,7)===month()}),em=count(a,function(e){return e.emotion}),tg=count(a,function(e){return e.tags}),p=new Date(cur.getFullYear(),cur.getMonth()-1,1),pk=p.getFullYear()+'-'+pad(p.getMonth()+1),b=all.filter(function(e){return (e.date||'').slice(0,7)===pk}).length;
    var h='<h2 class="mt-0">'+(cur.getMonth()+1)+'월 꿈 리포트</h2>';
    if(!a.length){$('report').innerHTML=h+'<p>이 달에는 아직 기록이 없습니다. 세 번만 적어도 자주 나오는 감정이 보이기 시작합니다.</p>';return}
    var days=count(a,function(e){return e.date}).length,neg=a.filter(function(e){return /불안|무서움|수치심|혼란/.test(e.emotion)}).length;
    h+='<div class="nums"><div><b>'+a.length+'</b>이번 달 기록</div><div><b>'+days+'일</b>적은 날</div><div><b>'+(a.length-b>0?'+':'')+(a.length-b)+'</b>지난달과의 차이</div><div><b>'+all.length+'</b>모두 합쳐</div></div>';
    if(em.length)h+='<h3>느낀 감정</h3>'+bars(em,'');
    if(tg.length)h+='<h3>자주 나온 것</h3>'+bars(tg,'t');
    if(a.length>=3)h+='<p>'+(em.length?'이 달에는 <b>'+esc(em[0][0])+'</b>을 가장 자주 적었습니다. ':'')+(tg.length?'‘'+esc(tg[0][0])+'’ 표시를 붙인 날의 전날에 비슷한 일이 있었는지 살펴보세요. ':'')+(neg>=4&&neg/a.length>.6?'힘든 꿈이 많은 달이었네요. <a href="nightmare.html">악몽 도움 페이지</a>를 함께 봐 주세요.':'')+'</p>';
    h+='<p><button type="button" class="btn small ghost" id="rp-card">리포트 그림으로 받기</button></p>';$('report').innerHTML=h;
    $('rp-card').onclick=function(){Site.card({top:cur.getFullYear()+'년 '+(cur.getMonth()+1)+'월',title:'이번 달의 꿈 '+a.length+'개',lines:[['느낀 감정',em.slice(0,3).map(function(x){return x[0]+' '+x[1]+'번'}).join(', ')||'기록 없음'],['자주 나온 것',tg.slice(0,3).map(function(x){return x[0]+' '+x[1]+'번'}).join(', ')||'기록 없음'],['적은 날',days+'일']]})};
  }
  function render(){
    var all=J.all(),q=$('e-q').value.trim(),em=$('e-emo').value,emos=count(all,function(e){return e.emotion});
    $('e-emo').innerHTML='<option value="">모든 감정</option>'+emos.map(function(x){return '<option'+(x[0]===em?' selected':'')+'>'+esc(x[0])+'</option>'}).join('');
    var a=all.filter(function(e){return (!sel||e.date===sel)&&(!em||e.emotion===em)&&(!q||((e.text||'')+' '+(e.tags||[]).join(' ')+' '+(e.emotion||'')).toLowerCase().indexOf(q.toLowerCase())>-1)});
    var f=sel||q||em;$('e-count').innerHTML=all.length?(f?(sel?esc(sel)+' ':'')+a.length+'개를 보고 있습니다. <button type="button" class="btn small ghost" id="e-clear">전체 보기</button>':'모두 '+all.length+'개'):'';
    $('entries-list').innerHTML=a.map(function(e){return '<div class="entry" data-id="'+esc(e.id)+'"><div class="entry-head"><b>'+esc(e.date||'')+'</b>'+(e.emotion?'<span>'+esc(e.emotion)+'</span>':'')+(e.tags||[]).map(function(t){return '<span class="tag">'+esc(t)+'</span>'}).join('')+'</div><p class="entry-text">'+esc(e.text)+'</p><p class="small">'+links(e.text||'')+'</p><div class="entry-actions"><button type="button" data-a="edit">고치기</button><button type="button" data-a="card">그림으로</button><button type="button" data-a="del">삭제</button></div></div>'}).join('')||'<div class="empty-state">'+(all.length?'조건에 맞는 기록이 없습니다.':'아직 기록이 없습니다. 위에서 낱말 하나만 적어 보세요.')+'</div>';
  }
  function refresh(){calendar();render()}
  function reset(){editing=null;$('f-text').value='';$('f-emotion').value='';$('f-date').value=Site.today();$('f-hint').textContent='';tagRow();$('w-title').textContent='자세히 적기';$('btn-save').textContent='기록 저장하기';$('btn-cancel').hidden=true}
  function kept(m){Site.toast(J.isMemoryFallback()?'이 화면에만 임시로 적어 두었습니다.':m)}
  $('btn-save').onclick=function(){
    var t=$('f-text').value.trim();if(!t){Site.toast('꿈 내용을 한 낱말이라도 적어 주세요.');$('f-text').focus();return}
    var o={date:$('f-date').value||Site.today(),text:t,tags:tags(),emotion:$('f-emotion').value};
    if(editing){J.update(editing,o);kept('고친 내용을 저장했습니다.')}else{J.add(o);kept('저장했습니다.')}reset();refresh();
  };
  $('btn-cancel').onclick=reset;
  function quick(){var t=$('qk-text').value.trim();if(!t){$('qk-text').focus();return}J.add({date:Site.today(),text:t,tags:[],emotion:''});$('qk-text').value='';kept('저장했습니다. 자세한 내용은 나중에 고치기로 더해도 됩니다.');refresh()}
  $('qk-save').onclick=quick;$('qk-text').addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.isComposing)quick()});
  Site.mic($('qk-mic'),$('qk-text'));if(Site.mic($('f-mic'),$('f-text')))$('mic-note').hidden=false;
  $('btn-append').onclick=function(){
    var add=[['압축','p-condensation'],['전치','p-displacement'],['낮의 잔재','p-residue']].map(function(x){var v=$(x[1]).value.trim();return v?'['+x[0]+'] '+v:''}).filter(Boolean).join('\n\n');
    if(!add){Site.toast('먼저 질문에 답을 적어 주세요.');return}
    $('f-text').value=($('f-text').value.trim()+'\n\n'+add).trim();['p-condensation','p-displacement','p-residue'].forEach(function(i){$(i).value=''});$('write').scrollIntoView();Site.toast('위 기록에 붙였습니다. 저장을 눌러 주세요.');
  };
  $('cal-prev').onclick=function(){cur=new Date(cur.getFullYear(),cur.getMonth()-1,1);calendar()};
  $('cal-next').onclick=function(){cur=new Date(cur.getFullYear(),cur.getMonth()+1,1);calendar()};
  $('cal-grid').onclick=function(e){var d=e.target.dataset.date;if(!d)return;sel=sel===d?null:d;refresh();if(sel)$('entries').scrollIntoView()};
  $('e-q').addEventListener('input',render);$('e-emo').addEventListener('change',render);
  $('e-count').onclick=function(e){if(e.target.id==='e-clear'){sel=null;$('e-q').value='';$('e-emo').value='';refresh()}};
  $('entries-list').onclick=function(e){
    var k=e.target.dataset.a;if(!k)return;var id=e.target.closest('.entry').dataset.id,x=J.all().filter(function(v){return v.id===id})[0];if(!x)return;
    if(k==='del'){var r=J.remove(id);if(editing===id)reset();refresh();Site.toast('기록을 지웠습니다.','되돌리기',function(){J.restore(r);refresh()})}
    if(k==='edit'){editing=id;$('f-date').value=x.date;$('f-text').value=x.text;$('f-emotion').value=x.emotion||'';tagRow(x.tags);$('w-title').textContent='기록 고치기';$('btn-save').textContent='고친 내용 저장';$('btn-cancel').hidden=false;$('write').scrollIntoView();$('f-text').focus()}
    if(k==='card')Site.card({top:x.date.replace(/-/g,'. '),title:'나의 꿈',lines:[['꿈',x.text.replace(/\s+/g,' ')]].concat(x.emotion?[['느낀 감정',x.emotion]]:[])});
  };
  $('ex-json').onclick=function(){var a=J.all();if(!a.length){Site.toast('내보낼 기록이 없습니다.');return}Site.download('꿈일기-'+Site.today()+'.json',JSON.stringify({app:'freud-dream-diary',version:1,entries:a},null,1),'application/json');Site.toast(a.length+'개를 파일로 저장했습니다.')};
  $('ex-txt').onclick=function(){var a=J.all();if(!a.length){Site.toast('내보낼 기록이 없습니다.');return}Site.download('꿈일기-'+Site.today()+'.txt','\ufeff'+a.map(function(e){return e.date+(e.emotion?' · '+e.emotion:'')+((e.tags||[]).length?' · '+e.tags.join(', '):'')+'\r\n'+e.text}).join('\r\n\r\n---\r\n\r\n'))};
  $('im-btn').onclick=function(){$('im-file').click()};
  $('im-file').onchange=function(){var f=this.files[0],me=this;if(!f)return;var r=new FileReader();r.onload=function(){try{var n=J.merge(JSON.parse(String(r.result).replace(/^\ufeff/,'')));$('im-msg').textContent=n?n+'개의 기록을 불러왔습니다.':'새로 더할 기록이 없습니다. 이미 있는 기록은 건너뛰었습니다.';refresh()}catch(e){$('im-msg').textContent='이 파일은 읽을 수 없습니다. 이 사이트에서 내보낸 .json 파일인지 확인해 주세요.'}me.value=''};r.readAsText(f)};
  var pd=new URLSearchParams(location.search).get('dream'),hit=DR.filter(function(d){return d.s===pd})[0];
  if(hit){tagRow([hit.t]);$('f-text').placeholder=hit.t+'에서 기억나는 장면을 적어 보세요.';$('write').scrollIntoView()}
  refresh();
})();
