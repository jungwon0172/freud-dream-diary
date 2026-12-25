(function(){
  var $=Site.$,esc=Site.esc,M={};DREAMS.forEach(function(d){if(d.s)M[d.s]=d});
  function show(){
    var ids=['c-a','c-b','c-c'].map(function(i){return $(i).value}).filter(function(v,i,a){return v&&a.indexOf(v)===i}),d=ids.map(function(i){return M[i]});
    if(d.length<2){$('c-res').innerHTML='<div class="none"><p>서로 다른 것을 두 가지 이상 골라 주세요.</p></div>';return}
    var name=d.map(function(x){return x.t}).join(' + '),pairs=[];
    for(var i=0;i<d.length;i++)for(var j=i+1;j<d.length;j++)pairs.push([d[i],d[j],PAIRS[[d[i].g,d[j].g].sort().join('+')]]);
    var known=d.filter(function(x){return d.some(function(y){return y!==x&&y.k.some(function(k){return k.length>1?x.mix.indexOf(k)>-1:new RegExp('(^|[\\s,])'+k+'(과|와|이|가|을|를|은|는|에|,|\\s)').test(x.mix)})})});
    $('c-res').innerHTML='<h2>'+esc(name)+'</h2><p class="lede">'+d.map(function(x){return '<b>'+esc(x.h)+'</b>'}).join(', ')+((d[d.length-1].h.slice(-1).charCodeAt(0)-44032)%28?'이라는 ':'라는 ')+(d.length>2?'세':'두')+' 주제가'+' 한 꿈에서 만났습니다.</p>'+
      pairs.map(function(p){return '<h3>'+esc(p[0].t)+'과 '+esc(p[1].t)+'</h3><p>'+esc(p[2])+'</p>'}).join('')+
      (known.length?'<h3>사전에 적힌 조합</h3>'+known.map(function(x){return '<p>'+esc(x.mix)+'</p>'}).join(''):'')+
      '<div class="tbl"><table><thead><tr><th>꿈</th><th>전해지는 말</th><th>마음으로 보면</th></tr></thead><tbody>'+d.map(function(x){return '<tr><td><a href="'+x.u+'">'+esc(x.t)+'</a></td><td>'+esc(x.x[0])+'</td><td>'+esc(x.x[1])+'</td></tr>'}).join('')+'</tbody></table></div>'+
      '<h3>이야기로 이어 보기</h3><p>두 가지 가운데 먼저 나온 것은 무엇이었나요? 먼저 나온 것을 ‘원인’, 나중에 나온 것을 ‘결과’로 놓고 요즘의 일로 한 문장을 만들어 보세요.</p>'+
      '<p><button type="button" class="btn small" id="c-save">일기에 저장</button> <button type="button" class="btn small ghost" id="c-card">카드 그림으로 받기</button></p>';
    $('c-save').onclick=function(){DreamJournal.add({date:Site.today(),text:'[조합 해석] '+name+'\n'+pairs[0][2],tags:d.map(function(x){return x.t}),emotion:''});Site.toast('꿈 일기에 저장했습니다.')};
    $('c-card').onclick=function(){Site.card({top:'꿈 조합 해석',title:name,lines:[['두 꿈이 만나면',pairs[0][2]]].concat(d.slice(0,2).map(function(x){return [x.t,x.x[1]]}))})};
  }
  $('c-b').selectedIndex=3;var a=new URLSearchParams(location.search).get('a');if(M[a]){$('c-a').value=a;if($('c-b').value===a)$('c-b').selectedIndex=1}
  $('c-go').onclick=function(){show();$('c-res').scrollIntoView({block:'nearest'})};
  document.querySelectorAll('[data-pair]').forEach(function(b){b.onclick=function(){var p=b.dataset.pair.split(',');$('c-a').value=p[0];$('c-b').value=p[1];$('c-c').value='';show();$('c-res').scrollIntoView()}});
})();
