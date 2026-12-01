import json,datetime,calendar,html
D=json.load(open('data.json'))
WD=["周一","周二","周三","周四","周五","周六","周日"]
def month_page(y,m):
    ev={}
    for s in D:
        for d,t in s["rel"]:
            ev.setdefault(d,[]).append((s,t))
    first=datetime.date(y,m,1); lead=first.weekday()
    nd=calendar.monthrange(y,m)[1]; rows=(lead+nd+6)//7
    cells=[]
    for i in range(rows*7):
        day=i-lead+1
        if day<1 or day>nd: cells.append('<div class="c out"></div>'); continue
        k=f"{y}-{m:02d}-{day:02d}"
        items=''.join(f'<div class="e{" est" if t.endswith("*") else ""}" style="--c:{s["color"]}"><b>{html.escape(s["short"])}</b> {html.escape(t.rstrip("*"))}</div>' for s,t in ev.get(k,[]))
        cells.append(f'<div class="c"><span class="n">{day}</span>{items}</div>')
    head=''.join(f'<div class="h">{w}</div>' for w in WD)
    return f'''<section class="pg"><div class="ph"><h2>{y}年{m}月</h2><span>追剧日历</span></div>
<div class="g" style="--rows:{rows}">{head}{''.join(cells)}</div>
<p class="fn">实线为官方公布的更新日，虚线为按规律推算、尚待确认。平台更新时间见“在追列表”。</p></section>'''
def status(s): return {"updating":"更新中","ended":"已完结"}.get(s,s)
def end_txt(s,ds):
    last=ds[-1][5:].replace('-','月')+'日'
    fin=any(('收官' in t) for _,t in s['rel'][-1:])
    if not fin: return '已公布到'+last
    return last+' 收官'+('（预计）' if s['rel'][-1][1].endswith('*') else '')
def lst():
    rows=''
    act=[x for x in D if x['status']!='ended']
    for s in act:
        ds=sorted(d for d,_ in s["rel"]); w=f'看到{s["watched"]}' if s["watched"] else ''
        rows+=f'<tr><td><i style="background:{s["color"]}"></i><b>{html.escape(s["title"])}</b></td><td>{s["platform"]}</td><td>{status(s["status"])}</td><td>{s["total"]}</td><td>{ds[0][5:].replace("-","月")}日 起<br>{end_txt(s,ds)}</td><td>{s["sched"]}</td><td>{w}</td></tr>'
    return f'''<section class="pg"><div class="ph"><h2>在追列表</h2><span>共 {len(act)} 部</span></div>
<table class="t"><tr><th>片名</th><th>平台</th><th>状态</th><th>总集数</th><th>播出时间</th><th>更新时间</th><th>我的进度</th></tr>{rows}</table>
<p class="fn">时间均为北京时间。</p></section>'''
def seen():
    done=[x for x in D if x['status']=='ended']
    pre=''
    for s in done:
        ds=sorted(d for d,_ in s['rel'])
        pre+=f'<tr><td><i style="background:{s["color"]}"></i><b>{html.escape(s["title"])}</b></td><td>剧</td><td>{ds[0][5:].replace("-","月")}日 – {ds[-1][5:].replace("-","月")}日（播出）</td><td>{s["platform"]} · {s["total"]}</td></tr>'
    blank=''.join('<tr><td></td><td></td><td></td><td></td></tr>' for _ in range(11-len(done)))
    return f'''<section class="pg"><div class="ph"><h2>看过</h2><span>已完结的自动放进来，其余手写记录</span></div>
<table class="t w"><tr><th style="width:34%">片名</th><th style="width:8%">类型</th><th style="width:24%">日期</th><th>平台与随想</th></tr>{pre}{blank}</table></section>'''
cover='''<section class="pg cover"><div class="ct"><p class="k">2026</p><h1>追剧追综艺日历</h1><p class="s">纪念册</p><div class="ln"></div><p class="d">2026年10月 – 12月 · 打印于 2026年12月1日</p></div></section>'''
css='''
@page{size:A4 landscape;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Noto Sans CJK SC",sans-serif;color:#2a2a2a;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:297mm;height:210mm;padding:12mm 14mm 10mm;page-break-after:always;position:relative;overflow:hidden}
.pg:last-child{page-break-after:auto}
.cover{display:flex;align-items:center;justify-content:center;text-align:center;background:#faf6ef}
.cover .k{font-family:"Noto Serif CJK SC",serif;font-size:20pt;letter-spacing:.5em;color:#a08968}
.cover h1{font-family:"Noto Serif CJK SC",serif;font-size:44pt;font-weight:700;margin:6mm 0 2mm;letter-spacing:.1em}
.cover .s{font-family:"Noto Serif CJK SC",serif;font-size:20pt;letter-spacing:.8em;color:#6b5b45}
.cover .ln{width:60mm;height:0;border-top:.6mm solid #c9b48f;margin:12mm auto 8mm}
.cover .d{font-size:11pt;color:#8a7b66}
.ph{display:flex;align-items:baseline;gap:6mm;border-bottom:.5mm solid #2a2a2a;padding-bottom:2mm;margin-bottom:4mm}
.ph h2{font-family:"Noto Serif CJK SC",serif;font-size:24pt;font-weight:700}
.ph span{font-size:10pt;color:#777}
.g{display:grid;grid-template-columns:repeat(7,1fr);grid-template-rows:auto repeat(var(--rows),1fr);gap:0;border-top:.25mm solid #999;border-left:.25mm solid #999;height:calc(210mm - 12mm - 10mm - 20mm - 8mm)}
.g .h{text-align:center;font-size:9pt;padding:1.2mm 0;background:#f1ede6;border-right:.25mm solid #999;border-bottom:.25mm solid #999;color:#555}
.c{border-right:.25mm solid #999;border-bottom:.25mm solid #999;padding:1mm 1.2mm;overflow:hidden;min-height:0}
.c.out{background:#f7f5f1}
.c .n{font-family:"Noto Serif CJK SC",serif;font-size:10pt;font-weight:700;display:block;margin-bottom:.6mm}
.e{font-size:6.8pt;line-height:1.25;border-left:.9mm solid var(--c);padding:.2mm 0 .2mm 1mm;margin-bottom:.5mm;background:color-mix(in srgb,var(--c) 10%,white)}
.e.est{border-left-style:dotted;background:#fff;outline:.2mm dashed var(--c);outline-offset:-.2mm}
.e b{font-weight:700}
.fn{position:absolute;left:14mm;bottom:6mm;font-size:8pt;color:#777}
.t{width:100%;border-collapse:collapse;font-size:10pt}
.t th{background:#f1ede6;text-align:left;padding:2.5mm;border:.25mm solid #999;font-weight:500}
.t td{border:.25mm solid #999;padding:2.5mm;vertical-align:top;line-height:1.5}
.t td i{display:inline-block;width:2.5mm;height:2.5mm;border-radius:50%;margin-right:2mm}
.t.w td{height:13mm}
'''
body=cover+month_page(2026,10)+month_page(2026,11)+month_page(2026,12)+lst()+seen()
open('memory.html','w').write(f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>追剧追综艺日历纪念册</title><style>{css}</style></head><body>{body}</body></html>')
