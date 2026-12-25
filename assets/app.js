/* 꿈 일기 저장. localStorage 를 쓸 수 없으면 화면이 열려 있는 동안만 기억합니다 */
(function(){
  var K='freud-dream-entries-v1',mem=null;
  try{localStorage.setItem('freud.t','1');localStorage.removeItem('freud.t')}catch(e){mem=[]}
  function all(){if(mem)return mem.slice();try{var a=JSON.parse(localStorage.getItem(K)||'[]');return Array.isArray(a)?a:[]}catch(e){return []}}
  function save(a){if(mem){mem=a;return false}try{localStorage.setItem(K,JSON.stringify(a));return true}catch(e){mem=a;return false}}
  function uid(){return 'd'+Date.now().toString(36)+Math.random().toString(36).slice(2,7)}
  window.DreamJournal={
    isMemoryFallback:function(){return !!mem},all:all,
    add:function(e){var a=all();a.unshift(Object.assign({id:uid(),createdAt:new Date().toISOString()},e));save(a);return a[0]},
    update:function(id,p){save(all().map(function(e){return e.id===id?Object.assign({},e,p,{updatedAt:new Date().toISOString()}):e}))},
    remove:function(id){var a=all(),i=a.findIndex(function(e){return e.id===id});if(i<0)return null;var x=a.splice(i,1)[0];save(a);return {entry:x,index:i}},
    restore:function(r){var a=all();a.splice(r.index,0,r.entry);save(a)},
    /* 백업 파일을 합칩니다. 같은 기록은 두 번 들어가지 않습니다 */
    merge:function(raw){
      var src=Array.isArray(raw)?raw:raw&&raw.entries;if(!Array.isArray(src))throw new Error('형식');
      var a=all(),seen={},n=0;a.forEach(function(e){seen[e.id]=1});
      src.forEach(function(e){
        if(!e||typeof e.text!=='string'||!/^\d{4}-\d\d-\d\d$/.test(e.date||''))return;
        var id=/^[\w-]{1,40}$/.test(e.id||'')?e.id:uid();if(seen[id])return;seen[id]=1;n++;
        a.push({id:id,createdAt:String(e.createdAt||new Date().toISOString()).slice(0,40),date:e.date,text:e.text.slice(0,20000),tags:(Array.isArray(e.tags)?e.tags:[]).map(String).slice(0,20),emotion:String(e.emotion||'').slice(0,20)});
      });
      a.sort(function(x,y){return x.date<y.date?1:x.date>y.date?-1:0});save(a);return n;
    }
  };
})();
