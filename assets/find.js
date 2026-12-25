(function(){
  var $=Site.$,esc=Site.esc,ans=[],D=DREAMS.filter(function(d){return d.s});
  var Q=[['무엇이 가장 기억에 남나요?','w',[['animal','동물이나 벌레'],['person','사람이나 귀신'],['nature','물, 불, 날씨, 산과 나무'],['thing','물건, 음식, 건물, 탈것'],['me','내 몸이나 나 자신']]],
    ['무슨 일이 있었나요?','v',[['chase','쫓기거나 위협받았다'],['lose','잃거나 빠지거나 무너졌다'],['gain','얻거나 잡거나 받았다'],['move','가거나 오르거나 떨어졌다'],['meet','누군가를 만났다'],['body','몸에 변화가 있었다'],['test','시험이나 할 일을 치렀다'],['watch','지켜보기만 했다']]],
    ['깼을 때 어떤 기분이었나요?','m',[['fear','무섭고 불안했다'],['sad','슬프거나 그리웠다'],['shame','부끄러웠다'],['joy','기쁘고 설렜다'],['confuse','어리둥절했다'],['calm','편안했다']]]];
  function step(){
    var i=ans.length;$('fd-back').hidden=!i;
    if(i===3){result();return}
    $('fd-res').innerHTML='';$('fd-step').textContent=(i+1)+' / 3';$('fd-q').textContent=Q[i][0];
    $('fd-opts').innerHTML=Q[i][2].map(function(o){return '<button type="button" data-v="'+o[0]+'">'+o[1]+'</button>'}).join('');
  }
  function result(){
    $('fd-step').textContent='찾았습니다';$('fd-q').textContent='이런 꿈이었나요?';$('fd-opts').innerHTML='';
    var W=[5,4,3],r=D.map(function(d,n){var s=0;Q.forEach(function(q,i){var p=d[q[1]].indexOf(ans[i]);if(p>-1)s+=W[i]-p*.7});return [s,-n,d]}).sort(function(a,b){return b[0]-a[0]||b[1]-a[1]}).slice(0,6);
    $('fd-res').innerHTML=r.map(function(x){var d=x[2];return '<a class="res" href="'+d.u+'"><span><b>'+esc(d.t)+'</b><span class="small">'+esc(d.d)+'</span></span></a>'}).join('')+'<p class="mt-16">여기에 없다면 <a href="index.html#search">문장으로 검색</a>하거나 <a href="symbols.html">전체 목록</a>을 살펴보세요.</p>';
  }
  $('fd-opts').onclick=function(e){var v=e.target.dataset.v;if(v){ans.push(v);step()}};
  $('fd-back').onclick=function(){ans.pop();step()};step();
})();
