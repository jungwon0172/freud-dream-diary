(function(){
  var EMO = {
    '불안': '꿈에서 불안했다면 지금 마음이 경계 태세에 있다는 뜻일 수 있습니다. 불안은 꿈의 소재보다 현실에서 아직 해결되지 않은 일을 가리키는 경우가 많으므로, 소재를 두려워하기보다 그 불안이 어디서 왔는지를 찾아보세요.',
    '평온': '꿈에서 평온했다면 지금의 변화나 상황을 받아들일 여유가 있다는 신호로 읽을 수 있습니다. 장면이 자극적이어도 감정이 편안했다면, 해석은 비교적 긍정적인 쪽으로 기우는 경우가 많습니다.',
    '그리움': '꿈에서 그리움을 느꼈다면 소재 자체보다 그것이 상징하는 시절, 사람, 감정을 그리워하는 것일 수 있습니다. 지금의 생활에서 채워지지 않은 것이 무엇인지 생각해 보세요.',
    '수치심': '꿈에서 수치심을 느꼈다면 타인의 평가나 체면에 대한 예민함이 높아진 상태일 수 있습니다. 최근 평가받거나 실수한 경험이 꿈으로 이어졌는지 살펴보세요.',
    '혼란': '꿈에서 혼란스러웠다면 선택이나 방향이 정해지지 않은 상태가 반영되었을 수 있습니다. 선택지를 종이에 적어 보면 혼란의 크기가 줄어드는 경우가 많습니다.',
    '해방감': '꿈에서 해방감을 느꼈다면 지금 벗어나고 싶은 부담이 있거나, 이미 하나의 매듭이 풀리고 있다는 신호일 수 있습니다. 해방감이 어떤 상황과 닮았는지 떠올려 보세요.',
    '기쁨': '꿈에서 기뻤다면 무엇이 채워진 기쁨이었는지 살펴보세요. 얻어서 기뻤는지, 함께여서 기뻤는지에 따라 지금 바라는 것이 다르게 보입니다.',
    '무서움': '꿈에서 무서웠다면 풀이보다 마음을 가라앉히는 일이 먼저입니다. 그다음 가장 무서웠던 순간의 바로 앞 장면을 떠올려 보세요. 두려움의 까닭은 절정보다 그 앞에 있는 경우가 많습니다.'
  };
  var LIFE = {
    work: '요즘 일이나 학업의 압박이 크다면 꿈은 낮 동안의 긴장을 정리하는 재료로 쓰였을 가능성이 큽니다. 프로이트가 말한 낮의 잔재처럼, 최근 업무와 평가의 장면이 꿈의 모양을 빌렸는지 확인해 보세요.',
    relation: '관계에 변화가 있다면 꿈은 그 사람과의 감정을 다른 이미지로 옮겨 보여 주고 있을 수 있습니다. 꿈속 인물이 누구를 닮았는지, 어떤 관계의 감정을 대신하는지 적어 보세요.',
    change: '큰 변화를 앞두고 있다면 새 환경에 대한 기대와 불안이 함께 꿈에 반영되기 쉽습니다. 꿈의 장면을 변화에 대한 걱정 목록으로 바꿔 보면 준비할 일이 보입니다.',
    money: '금전 문제가 신경 쓰이는 시기에는 돈과 직접 관련 없는 소재도 안정과 결핍의 이야기로 읽히는 경우가 있습니다. 꿈이 재정적 결정의 근거가 되지는 않으므로, 현실의 수입과 지출 계획을 먼저 점검하세요.',
    tired: '많이 지치고 수면이 부족한 때에는 꿈이 더 생생하고 불쾌해지는 경향이 보고됩니다. 이럴 때는 해석보다 수면 시간과 취침 전 습관을 먼저 점검하는 것이 효과적입니다.',
    stable: '특별한 일이 없고 평온한 시기라면 꿈은 오래된 기억이나 내면의 관심사를 가볍게 꺼내 놓은 것일 수 있습니다. 재미있는 이야기로 즐기되, 반복되는 소재가 있는지만 기록해 보세요.'
  };
  var $ = function(id){ return document.getElementById(id); };
  function esc(s){ return String(s).replace(/[&<>]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]; }); }
  function find(slug){ for (var i=0;i<INTERP_DATA.length;i++) if (INTERP_DATA[i].slug===slug) return INTERP_DATA[i]; return INTERP_DATA[0]; }
  function fillSituations(){
    var d = find($('i-dream').value), sel = $('i-sit'); sel.innerHTML = '';
    d.situations.forEach(function(s, i){ var o = document.createElement('option'); o.value = i; o.textContent = s[0]; sel.appendChild(o); });
  }
  var last = null;
  function show(){
    var d = find($('i-dream').value), s = d.situations[+$('i-sit').value] || d.situations[0];
    var emo = $('i-emo').value, life = $('i-life').value;
    last = {d:d, s:s, emo:emo};
    var q = d.check.map(function(c){ return '<li>'+esc(c)+'</li>'; }).join('');
    $('i-result').innerHTML =
      '<div class="entry"><h3 class="qa-q">① 장면의 의미 — '+esc(s[0])+'</h3><p class="entry-text">'+esc(s[1])+'</p></div>'+
      '<div class="entry"><h3 class="qa-q">② 전통 해몽에서는</h3><p class="entry-text">'+esc(d.traditional)+'</p></div>'+
      '<div class="entry"><h3 class="qa-q">③ 느낀 감정으로 보면 — '+esc(emo)+'</h3><p class="entry-text">'+esc(EMO[emo])+'</p></div>'+
      '<div class="entry"><h3 class="qa-q">④ 요즘의 상황과 연결하면</h3><p class="entry-text">'+esc(LIFE[life])+'</p></div>'+
      '<div class="entry"><h3 class="qa-q">⑤ 나에게 던져 볼 질문</h3><ul class="plain-list">'+q+'</ul><p class="entry-text">'+esc(d.action)+'</p></div>'+
      '<p class="mt-16"><a class="btn small" href="dream/'+d.slug+'.html">'+esc(d.title)+' 전체 풀이 보기</a> <button class="btn small ghost" id="i-save" type="button">일기에 저장</button> <button class="btn small ghost" id="i-card" type="button">카드 그림으로 받기</button> <span id="i-msg" class="small"></span></p>';
    $('i-card').onclick = function(){ Site.card({top:'맞춤 해석', title:last.s[0], lines:[['장면의 의미', last.s[1]], ['느낀 감정: '+last.emo, EMO[last.emo].split('. ')[0]+'.'], ['나에게 던져 볼 질문', last.d.check[0]]]}); };
    var b = $('i-save');
    if (b) b.onclick = function(){
      try {
        var text = '[맞춤 해석] ' + last.d.title + ' / ' + last.s[0] + ' / 감정: ' + last.emo;
        if (window.DreamJournal && window.DreamJournal.add) {
          window.DreamJournal.add({ date: Site.today(), text: text, tags: [last.d.title], emotion: last.emo });
          $('i-msg').textContent = '꿈 일기에 저장했습니다.';
        } else { $('i-msg').textContent = '일기 기능을 불러오지 못했습니다.'; }
      } catch(e){ $('i-msg').textContent = '저장하지 못했습니다.'; }
    };
  }
  document.addEventListener('DOMContentLoaded', function(){
    if (!window.INTERP_DATA || !$('i-dream')) return;
    try {
      var m = location.search.match(/dream=([a-z_]+)/);
      if (m) $('i-dream').value = m[1];
    } catch(e){}
    fillSituations();
    $('i-dream').addEventListener('change', fillSituations);
    $('i-go').addEventListener('click', show);
  });
})();
