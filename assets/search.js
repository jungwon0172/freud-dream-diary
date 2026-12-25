/* 문장 검색: 조사와 '꿈' 같은 말을 떼고, 비슷한 말까지 함께 찾습니다 */
(function(){
  var $=Site.$,esc=Site.esc,input=$('q');if(!input||!window.DREAMS)return;
  var TAIL=/(에게서|한테서|으로|에서|에게|한테|까지|부터|이랑|하고|처럼|이가|이는|이를|이|가|은|는|을|를|에|의|도|로|와|과|랑|만|들)$/;
  var STOP={'꿈':1,'해몽':1,'꿈해몽':1,'뜻':1,'의미':1,'풀이':1,'꿨어요':1,'꾸었어요':1,'나왔어요':1,'나오는':1,'나온':1,'나와요':1,'제가':1,'내가':1,'나는':1,'저는':1,'어제':1,'어젯밤':1,'계속':1,'자꾸':1,'너무':1,'있는':1,'있었어요':1,'했어요':1,'하는':1,'갑자기':1,'막':1,'집에':1,'집':0};
  function flat(s){return s.toLowerCase().replace(/[\s·?!.,"'()/]+/g,'')}
  function strip(w){w=w.replace(/꿈?해몽$/,'').replace(/꿈(이|을|은|에|에서)?$/,'')||w;for(var i=0;i<2;i++){var n=w.replace(TAIL,'');if(!n||n===w||(w.length===2&&!ONE[n]&&KEY[w]))break;if(KEY[w])break;w=n}return w}
  var KEY={},ONE={};DREAMS.forEach(function(d){d.k.forEach(function(k){k=flat(k);KEY[k]=1;if(k.length===1)ONE[k]=1})});
  function find(q){
    var f=flat(q);if(!f)return [];
    var ws=q.split(/[\s,.?!]+/).filter(function(w){return w&&STOP[w]!==1}).map(strip).filter(Boolean);
    return DREAMS.map(function(d){
      var s=0,t=flat(d.t),core=f.replace(/꿈?해몽$|꿈$/,'');
      if(t===f||t===core)s+=60;
      else if(core.length>1&&t.indexOf(core)>-1)s+=26;
      d.a.forEach(function(a){a=flat(a);if(a===f)s+=50;else if(f.length>2&&(a.indexOf(core)>-1&&core.length>1))s+=16;else if(a.length>3&&f.indexOf(a)>-1)s+=30});
      d.k.forEach(function(k,i){k=flat(k);
        if(k.length>1&&f.indexOf(k)>-1)s+=18+k.length*2-Math.min(i,4);
        else ws.forEach(function(w){if(w===k)s+=22;else if(k.length>1&&w.length>1&&k.indexOf(w)===0)s+=8})});
      var hit=0;if(d.c==='상황별'||d.c==='읽을거리')ws.forEach(function(w){var one=w.length===1;if(!one&&(t.indexOf(w)>-1||w.length>2&&t.indexOf(w.slice(0,-1))>-1))hit++;else if(one&&new RegExp('(^|\\s)'+w+'(이|가|을|를|은|는|에|에게|\\s|$)').test(d.t))hit++});
      if(hit)s+=hit>1?hit*17:(d.c==='상황별'?9:6);
      return [s,d];
    }).filter(function(x){return x[0]>7}).sort(function(a,b){return b[0]-a[0]}).slice(0,8).map(function(x){return x[1]});
  }
  window.dreamFind=find;
  function render(){
    var q=input.value.trim(),out=$('q-res'),cnt=$('q-count');
    if(!q){out.innerHTML='';cnt.textContent='';return}
    var r=find(q);
    if(r.length){cnt.textContent=r.length+'개를 찾았습니다.';
      out.innerHTML=r.map(function(d){return '<a class="res" href="'+Site.root+d.u+'"><span><b>'+esc(d.t)+'</b> <span class="small" style="display:inline">'+esc(d.c)+'</span><span class="small">'+esc(d.d)+'</span></span></a>'}).join('');return}
    cnt.textContent='';
    out.innerHTML='<div class="none"><p><b>‘'+esc(q)+'’에 맞는 글을 아직 찾지 못했습니다.</b></p><p>가장 또렷했던 것 하나만 짧게 적어 보세요. ‘뱀’, ‘계단’, ‘싸움’처럼요. 떠오르지 않는다면 아래 방법도 있습니다.</p><p><a class="btn small" href="'+Site.root+'find.html">세 가지 골라서 찾기</a> <a class="btn small ghost" href="'+Site.root+'associate.html">스스로 풀어 보기</a></p></div>';
  }
  var t;input.addEventListener('input',function(){clearTimeout(t);t=setTimeout(render,120)});
  input.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.isComposing){render();var a=$('q-res').querySelector('a');if(a)a.focus()}});
  $('pop').onclick=function(e){var q=e.target.dataset.q;if(q){input.value=q;render()}};
  Site.mic($('q-mic'),input,render);
  if(Site.$('q-mic')&&!$('q-mic').hidden)$('q-mic').addEventListener('click',function(){input.value=''},true);
  var p=new URLSearchParams(location.search).get('q');if(p){input.value=p;render()}
  if(location.hash==='#search')input.focus();
  addEventListener('hashchange',function(){if(location.hash==='#search')input.focus()});
})();
