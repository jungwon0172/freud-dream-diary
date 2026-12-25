(function(){
  var $=Site.$,esc=Site.esc,box=$('as-body'),S={scene:'',part:['','',''],word:['','',''],link:''},n=0,k=0,tm;
  function mark(i){[].forEach.call($('as-steps').children,function(l,j){l.classList.toggle('on',j===i)})}
  function btns(back,next){return '<p>'+(back?'<button type="button" class="btn ghost" id="as-b">이전</button> ':'')+'<button type="button" class="btn" id="as-n">'+next+'</button> <span class="small" id="as-m" aria-live="polite"></span></p>'}
  function need(el,m){el.focus();$('as-m').textContent=m}
  function draw(){
    clearInterval(tm);
    if(n===0){mark(0);box.innerHTML='<label class="field-label" for="as-1">가장 또렷한 장면 하나를 한두 문장으로 적어 주세요.</label><textarea id="as-1" placeholder="예: 비 오는 운동장에서 신발 한 짝을 찾고 있었다."></textarea>'+btns(0,'다음');$('as-1').value=S.scene;
      $('as-n').onclick=function(){S.scene=$('as-1').value.trim();if(!S.scene)return need($('as-1'),'장면을 먼저 적어 주세요.');n=1;draw()}}
    else if(n===1){mark(1);box.innerHTML='<p class="small">'+esc(S.scene)+'</p><p>이 장면을 조각으로 나누어 보세요. 사람, 물건, 장소 가운데 마음이 가는 것을 고릅니다. 두 개만 적어도 됩니다.</p>'+[0,1,2].map(function(i){return '<div class="field"><label class="field-label" for="as-p'+i+'">조각 '+(i+1)+'</label><input type="text" id="as-p'+i+'" placeholder="'+['비 오는 운동장','신발 한 짝','아무도 없는 느낌'][i]+'"></div>'}).join('')+btns(1,'다음');
      S.part.forEach(function(v,i){$('as-p'+i).value=v});$('as-b').onclick=function(){n=0;draw()};
      $('as-n').onclick=function(){S.part=[0,1,2].map(function(i){return $('as-p'+i).value.trim()});if(!S.part.some(Boolean))return need($('as-p0'),'조각을 하나 이상 적어 주세요.');k=S.part.findIndex(Boolean);n=2;draw()}}
    else if(n===2){mark(2);box.innerHTML='<h3 class="mt-0">‘'+esc(S.part[k])+'’</h3><p>이 말을 듣고 떠오르는 것을 거르지 말고 적으세요. 상관없어 보이는 것도 좋습니다.</p><p><button type="button" class="btn small ghost" id="as-t">1분 재기</button> <span id="as-c" class="breath" aria-live="off"></span></p><textarea id="as-w" aria-label="떠오르는 말"></textarea><p><button type="button" class="btn small ghost mic" id="as-mic" hidden>말로 적기</button></p>'+btns(1,'다음');
      $('as-w').value=S.word[k];Site.mic($('as-mic'),$('as-w'));
      $('as-t').onclick=function(){clearInterval(tm);var s=60;$('as-w').focus();$('as-c').textContent='60초';tm=setInterval(function(){s--;$('as-c').textContent=s>0?s+'초':'1분이 지났습니다. 더 떠오르면 계속 적어도 됩니다.';if(s<=0)clearInterval(tm)},1000)};
      var go=function(d){S.word[k]=$('as-w').value.trim();var i=k+d;while(i>=0&&i<3&&!S.part[i])i+=d;if(i<0){n=1}else if(i>2){n=3}else k=i;draw()};
      $('as-b').onclick=function(){go(-1)};$('as-n').onclick=function(){if(!$('as-w').value.trim())return need($('as-w'),'낱말 하나라도 적어 주세요.');go(1)}}
    else{mark(3);box.innerHTML='<div class="tbl"><table><thead><tr><th>조각</th><th>떠오른 것</th></tr></thead><tbody>'+S.part.map(function(p,i){return p?'<tr><td>'+esc(p)+'</td><td>'+esc(S.word[i])+'</td></tr>':''}).join('')+'</tbody></table></div><p>오른쪽 칸을 소리 내어 읽어 보세요. 되풀이되는 사람, 시기, 감정이 있나요?</p><label class="field-label" for="as-l">이 꿈은 요즘의 어떤 일과 닮았나요?</label><textarea id="as-l" placeholder="예: 혼자만 준비가 안 된 것 같은 새 프로젝트"></textarea><p><button type="button" class="btn ghost" id="as-b">이전</button> <button type="button" class="btn" id="as-n">일기에 저장</button> <button type="button" class="btn ghost" id="as-r">처음부터</button> <span class="small" id="as-m" aria-live="polite"></span></p>';
      $('as-l').value=S.link;$('as-b').onclick=function(){S.link=$('as-l').value;k=2;while(!S.part[k])k--;n=2;draw()};
      $('as-r').onclick=function(){S={scene:'',part:['','',''],word:['','',''],link:''};n=0;draw()};
      $('as-n').onclick=function(){S.link=$('as-l').value.trim();DreamJournal.add({date:Site.today(),text:S.scene+'\n\n'+S.part.map(function(p,i){return p?'['+p+'] '+S.word[i]:''}).filter(Boolean).join('\n')+(S.link?'\n\n[닮은 일] '+S.link:''),tags:['자유연상'],emotion:''});this.disabled=true;$('as-m').innerHTML='저장했습니다. <a href="diary.html#entries">일기에서 보기</a>'}}
  }
  draw();
})();
