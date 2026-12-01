  /* ---------- 国内 AI 半自动更新 ---------- */
  function aiList(only){
    var src=only?[only]:state.shows.filter(function(s){return s.status!=="dropped"&&s.status!=="ended"});
    return src.map(function(s,i){
      var bits=[];
      if(s.platform&&s.platform!=="待确认")bits.push("平台："+s.platform);
      var tm=/共\s*(\d+)\s*(集|期)/.exec(s.schedule||"");var tot=s.total||(tm&&tm[1]);
      if(tot)bits.push("总集数："+tot);
      var nx=nextRelease(s);if(nx)bits.push("目前记的下次更新："+nx.d+(nx.time?" "+nx.time:"")+(nx.t?" "+nx.t:""));
      return (i+1)+". 《"+s.title+"》"+(bits.length?"（"+bits.join("，")+"）":"");
    }).join("\n");
  }
  function aiPrompt(only){
    var list=aiList(only);
    if(!list)return "";
    var nt=($("aiNote")&&$("aiNote").value||"").trim();
    var extra=nt?"\n6. 下面是我自己知道的情况，和网上查到的不一致时以我写的为准，请一起整理成上面的格式：\n"+nt:"";
    return "请先开启联网搜索。今天是"+todayKey+"（北京时间）。\n"+
"我在追下面这些国产剧或综艺，请逐个联网查它们最新的官方更新安排，优先看官方微博的「追剧日历」海报、平台官方账号和平台详情页，不要凭印象回答。\n\n"+list+"\n\n"+
"要求：\n"+
"1. 只输出一段 JSON 数组，不要任何解释，不要加 ```，每部一项，格式如下：\n"+
"[{\"title\":\"片名，必须和上面一字不差\",\"platform\":\"更新平台，多个用+连接\",\"status\":\"updating 或 upcoming 或 ended\",\"total\":总集数的数字,\"schedule\":\"一句话，如 每天18:00更新2集，会员首更3集\",\"releases\":[{\"d\":\"2026-12-01\",\"k\":\"update\",\"t\":\"第6-7集\",\"time\":\"18:00\",\"est\":false}]}]\n"+
"2. status：已开播还没完结用 updating，还没开播用 upcoming，已全部播完用 ended。\n"+
"3. releases 要从首播日起，把官方公布过的每个更新日都列出来，已经播过的和还没播的都要；k 只能是 premiere（首播日）、update（普通更新）、finale（大结局）；time 用北京时间 24 小时制；t 写这天更新的集数，不确定可以留空。查不到的日子宁可不写，不要编。\n"+
"4. 官方没公布、只是按规律推算的日期，est 写 true；完全不知道的就不要写，千万不要编造。\n"+
"5. 查不到的字段整个省略，不要写“未知”。"+extra;
  }
  function copyText(t,okMsg,failMsg){
    (navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(t):Promise.reject()).then(function(){toast(okMsg)},function(){
      var ta=$("aiFallback");ta.style.display="block";ta.value=t;ta.focus();ta.select();toast(failMsg||"请手动全选复制上面的内容");
    });
  }
  function askRecheck(s){
    var p=aiPrompt(s);if(!p)return;
    safe(function(){return coll.doc(s.id).update({recheck:true})},null);
    copyText(p,"已复制提示词，去豆包、Kimi、元宝或 DeepSeek（开联网搜索）粘贴发送，再把回答粘贴到上面的「更新日历」框里");
  }
  function cleanRel(r,today){
    if(!r||typeof r!=="object")return null;
    if(!/^\d{4}-\d{2}-\d{2}$/.test(String(r.d||"")))return null;
    var k=(r.k==="premiere"||r.k==="finale")?r.k:"update";
    var o={d:r.d,k:k,t:String(r.t||"").slice(0,30)};
    if(/^\d{1,2}:\d{2}$/.test(String(r.time||"")))o.time=String(r.time).length===4?"0"+r.time:String(r.time);
    if(r.est===true)o.est=true;
    if(r.p===true)o.p=true;
    return o;
  }
  function extractJSON(txt){
    txt=String(txt||"").replace(/```(?:json)?/gi,"");
    var a=txt.search(/[\[{]/);if(a<0)return null;
    var open=txt.charAt(a),close=open==="["?"]":"}",b=txt.lastIndexOf(close);
    if(b<a)return null;
    try{return JSON.parse(txt.slice(a,b+1))}catch(e){return null}
  }
  function norm(s){return String(s||"").replace(/[《》\s“”"']/g,"").toLowerCase()}
  async function aiImport(){
    var msg=$("aiMsg"),raw=$("aiIn").value;
    var v=extractJSON(raw);
    if(!v){msg.textContent="没有读到有效的内容。请把 AI 回答里的那一整段 [ ... ] 完整复制过来，不要漏掉开头和结尾。";return}
    if(v&&!Array.isArray(v)&&Array.isArray(v.shows)){
      if(!confirm("这是一份备份文件，导入会用它替换现在页面里的全部数据，确定吗？"))return;
      var st={shows:{},views:{},upcoming:{},wallpapers:{},settings:{}};
      function put(n,arr){(arr||[]).forEach(function(o){var id=o.id||Math.random().toString(36).slice(2,10);var c=Object.assign({},o);delete c.id;st[n][id]=c})}
      put("shows",v.shows);put("views",v.views);put("upcoming",v.upcoming);
      window.__store.replaceAll(st);msg.textContent="已恢复备份。";$("aiIn").value="";return;
    }
    if(!Array.isArray(v))v=[v];
    var ok=[],miss=[],today=todayKey;
    for(var i=0;i<v.length;i++){
      var it=v[i];if(!it||!it.title)continue;
      var key=norm(it.title);
      var s=state.shows.filter(function(x){return norm(x.title)===key})[0]||state.shows.filter(function(x){var n=norm(x.title);return n&&(n.indexOf(key)>=0||key.indexOf(n)>=0)})[0];
      if(!s){miss.push(it.title);continue}
      var upd={recheck:false,checkedAt:today};
      if(it.platform&&String(it.platform)!=="未知")upd.platform=String(it.platform).slice(0,30);
      if(it.status==="updating"||it.status==="upcoming"||it.status==="ended")upd.status=it.status;
      var tot=parseInt(it.total,10);if(tot>0&&tot<1000)upd.total=tot;
      if(it.schedule)upd.schedule=String(it.schedule).slice(0,120);
      var rel=(Array.isArray(it.releases)?it.releases:[]).map(function(r){return cleanRel(r,today)}).filter(Boolean);
      if(rel.length){
        var have={};rel.forEach(function(r){have[r.d]=1});
        var keep=(s.releases||[]).filter(function(r){return !have[r.d]&&(r.d<today||!r.est)});
        upd.releases=keep.concat(rel).sort(function(a,b){return a.d<b.d?-1:(a.d>b.d?1:0)});
        if(!upd.status&&s.status==="pending")upd.status="updating";
      }
      try{await coll.doc(s.id).update(upd);ok.push(s.title)}catch(e){miss.push(it.title)}
    }
    msg.textContent=(ok.length?"已更新："+ok.map(function(t){return "《"+t+"》"}).join("")+"。":"")+(miss.length?"没对上片名的："+miss.join("、")+"（请检查片名是否和列表里一致）。":"");
    if(ok.length){$("aiIn").value="";toast("已更新 "+ok.length+" 部")}
  }
  $("aiCopy").addEventListener("click",function(){
    var p=aiPrompt();
    if(!p){toast("在追列表还是空的，先在下面写下片名加进去");return}
    copyText(p,"已复制提示词，去豆包、Kimi、元宝或 DeepSeek（开联网搜索）粘贴发送");
  });
  $("aiGo").addEventListener("click",function(){aiImport()});
