(function(){
  window.__CN=true;
  var KEY="dramaCalendar.standalone.v1", store={};
  try{store=JSON.parse(localStorage.getItem(KEY)||"{}")||{}}catch(e){store={}}
  function persist(){try{localStorage.setItem(KEY,JSON.stringify(store))}catch(e){throw {code:"quota_exceeded",message:"浏览器存储空间不足"}}}
  var subs=[];
  function rid(){return Math.random().toString(36).slice(2,10)+Date.now().toString(36).slice(-4)}
  function copy(o){return JSON.parse(JSON.stringify(o))}
  function mk(n,id){var d=copy(store[n][id]);return {id:id,data:function(){return Object.freeze(d)}}}
  function fire(n){
    subs.slice().forEach(function(s){
      if(s.n!==n)return;
      try{
        if(s.id==null){s.cb({docs:Object.keys(store[n]||{}).map(function(id){return mk(n,id)})})}
        else{s.cb((store[n]&&store[n][s.id])?mk(n,s.id):{id:s.id,data:function(){return undefined}})}
      }catch(e){}
    });
  }
  function merge(t,d){Object.keys(d).forEach(function(k){var v=d[k];if(v&&typeof v==="object"&&!Array.isArray(v)&&v.__delete__===true)delete t[k];else t[k]=copy(v)})}
  function sub(n,id,cb){var s={n:n,id:id,cb:cb};subs.push(s);setTimeout(function(){fire(n)},0);return function(){subs=subs.filter(function(x){return x!==s})}}
  function collection(n){
    store[n]=store[n]||{};
    return {
      onSnapshot:function(cb){return sub(n,null,cb)},
      add:function(d){var id=rid();store[n][id]=copy(d);persist();fire(n);return Promise.resolve({id:id})},
      doc:function(id){
        id=id||rid();
        return {
          id:id,
          onSnapshot:function(cb){return sub(n,id,cb)},
          update:function(d){if(!store[n][id])return Promise.reject({code:"invalid_argument",message:"记录不存在"});merge(store[n][id],d);persist();fire(n);return Promise.resolve()},
          set:function(d){store[n][id]=copy(d);persist();fire(n);return Promise.resolve()},
          delete:function(){delete store[n][id];persist();fire(n);return Promise.resolve()}
        };
      }
    };
  }
  window.__store={get:function(){return store},replaceAll:function(o){o.__assets=store.__assets||{};store=o;persist();Object.keys(store).forEach(fire)}};
  window.claude={use:function(name){
    if(name==="db")return Promise.resolve({collection:collection});
    if(name==="downloads")return Promise.resolve({save:function(o){
      var b=new Blob([o.data],{type:/\.html$/.test(o.filename||"")?"text/html":"application/json"}),a=document.createElement("a");
      a.href=URL.createObjectURL(b);a.download=o.filename||"backup.json";document.body.appendChild(a);a.click();
      setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500);return Promise.resolve()}});
    if(name==="assets")return Promise.resolve({upload:function(blob){return new Promise(function(res,rej){
      var fr=new FileReader();fr.onload=function(){
        var id=rid();store.__assets=store.__assets||{};store.__assets[id]=fr.result;
        try{persist();res({id:id})}catch(e){delete store.__assets[id];rej({code:"quota_exceeded",message:"浏览器存不下了，先移除几张旧的"})}
      };fr.onerror=function(){rej({message:"图片读取失败"})};fr.readAsDataURL(blob)})}});
    return Promise.resolve(null);
  }};
  window.__assetUrl=function(id){return (store.__assets&&store.__assets[id])||""};
})();
