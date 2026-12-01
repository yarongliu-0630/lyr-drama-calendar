import re,base64
s=open('/home/claude/drama-calendar.html').read()
shim=open('/home/claude/cn/shim.js').read()
ai=open('/home/claude/cn/ai.js').read()

i=s.rindex('<script')
s=s[:i]+'<script>\n'+shim+'</script>\n'+s[i:]

b=base64.b64encode(open('/home/claude/pub/wallpapers/w0.jpg','rb').read()).decode()
assert 'var BUNDLED=["wallpapers/w0.jpg"];' in s
s=s.replace('var BUNDLED=["wallpapers/w0.jpg"];','var BUNDLED=["data:image/jpeg;base64,'+b+'"];')

assert 'function fr(d,time){' in s and 'function tmTxt(r){\n    if(!r||!r.time)return "";' in s
s=s.replace('function fr(d,time){','function fr(d,time){\n    if(window.__CN)return /^\\d{1,2}:\\d{2}$/.test(time||"")?{t:time,shift:0}:null;',1)
s=s.replace('function tmTxt(r){\n    if(!r||!r.time)return "";','function tmTxt(r){\n    if(!r||!r.time)return "";\n    if(window.__CN)return "北京 "+r.time;',1)
s=s.replace('格子里的时间是巴黎时间，点开某天可以看北京时间','格子里的时间都是北京时间')

s=s.replace('<section class="glass panel">\n      <h2>待播剧发现','<section class="glass panel" style="display:none">\n      <h2>待播剧发现',1)
s=s.replace('</style>','#wpHint{display:none}\n#aiPanel textarea{width:100%;box-sizing:border-box;margin-top:8px;border-radius:12px;border:1px solid var(--line);background:var(--glass);color:var(--text);font:inherit;font-size:12px;padding:8px;resize:vertical}\n#aiPanel ol{margin:6px 0 0;padding-left:18px;font-size:12px;line-height:1.7;color:var(--muted)}\n</style>',1)

s=s.replace('"/_blob/"+w.assetId','window.__assetUrl(w.assetId)').replace("url('/_blob/\"+w.assetId+\"')","url('\"+window.__assetUrl(w.assetId)+\"')")
s=s.replace('1920/Math.max','1400/Math.max').replace('"image/jpeg",0.86','"image/jpeg",0.78')
s=s.replace('写下片名，之后交给 Claude 查','只写片名就行')
s=re.sub(r'<p class="hint">只需要写片名，平台和更新时间都由 Claude 查。.*?</p>','<p class="hint">只写片名，平台和更新时间用上面的「更新日历」让 AI 帮你查。</p>',s,flags=re.S)
s=s.replace('待核对（对 Claude 说「现在查」即可）','已点过「现在查」，等你把 AI 的回答导入')
s=s.replace('已加入，等待查询','已加入，记得点上面的「复制提示词」去查一下')
s=s.replace('已加入追剧列表，等待查询','已加入追剧列表')
s=s.replace('等待 Claude 查询更新时间','等待查询更新时间')
s=s.replace('Claude','AI') if False else s

s,n=re.subn(r'  function askRecheck\(s\)\{.*?\n  \}\n','',s,count=1,flags=re.S)
assert n==1 and 'function askRecheck' not in s

panel='''    <section class="glass panel" id="aiPanel">
      <h2>更新日历 <small>用豆包、Kimi、元宝、DeepSeek 等</small></h2>
      <ol>
        <li>查不全的话，可以先把你自己知道的写在第一个框里，再点「复制提示词」</li>
        <li>打开任意一个 AI（记得开联网搜索），粘贴发送</li>
        <li>把它回答的那一整段复制回来，贴在下面，点「导入」</li>
      </ol>
      <div class="acts" style="margin-top:10px"><button class="btn" id="aiCopy">复制提示词</button></div>
      <textarea id="aiNote" rows="2" placeholder="可选：你自己知道的信息，比如“12月5日更新第14-15集”，复制提示词时会一起带上"></textarea>
      <textarea id="aiIn" rows="4" placeholder="把 AI 的回答粘贴在这里"></textarea>
      <textarea id="aiFallback" rows="5" style="display:none"></textarea>
      <div class="acts" style="margin-top:8px"><button class="btn" id="aiGo">导入</button></div>
      <p class="hint" id="aiMsg">每部剧卡片上的「现在查」只查那一部。建议每周日更新一次。</p>
    </section>
'''
assert '<aside class="side">\n' in s
s=s.replace('<aside class="side">\n','<aside class="side">\n'+panel,1)
assert '  /* ---------- boot ---------- */' in s
s=s.replace('  /* ---------- boot ---------- */',ai+'\n  /* ---------- boot ---------- */',1)
open('/home/claude/cn/index.html','w').write(s)
print(len(s))
