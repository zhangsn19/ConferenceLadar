"""Chinese reading copy with embedded vector charts."""
from math import log
from reproduce import OUT, ROOT


def write(data,cohort,metrics,preds):
    def page(n,label):
        return f'<section><header><b>ConferenceLadar　 /　{label}</b><span>2026 年 12 月 27 日</span></header><footer>AI 会议投稿研究　 /　<a href="https://github.com/zhangsn19/ConferenceLadar">数据与复算代码</a>　　{n} / 2</footer>'
    def table(columns,rows):
        return '<table><tr>'+''.join('<th>'+z+'</th>' for z in columns.split())+'</tr>'+''.join('<tr>'+''.join('<td>'+str(z)+'</td>' for z in row)+'</tr>' for row in rows)+'</table>'
    s="""<!doctype html><html lang=zh-CN><meta charset=utf-8><title>AI 会议投稿量的跨年变化与事件拟合</title><style>
    @page{size:A4;margin:0}*{box-sizing:border-box}body{font:14px/1.65 "PingFang SC",sans-serif;color:#192e38;background:#eee;margin:0}section{width:210mm;height:297mm;margin:12px auto;background:white;padding:12mm 16mm;position:relative}header,footer{font-size:12px;border-top:1.5px solid #23414c;padding:6px 0;display:flex;justify-content:space-between}footer{position:absolute;bottom:8mm;left:16mm;right:16mm;color:#596e76;border-top:1px solid #acb5b7}h1{font:bold 29px "Songti SC",serif;margin:12px 0}h2{font-size:17px;margin:14px 0 6px}p{margin:6px 0}b,a{color:#006c75}table{border-collapse:collapse;width:100%;font:13px/1.55 "PingFang SC";font-variant-numeric:tabular-nums}td,th{padding:4px 9px;text-align:right;border-bottom:1px solid #d2dcde}td:first-child,th:first-child{text-align:left}th{background:#edf5f5}small{display:block;color:#405965;font-size:12px;margin:6px 0}svg{display:block;width:100%;font:12px "PingFang SC"}aside{padding:8px 0;font:18px Georgia;text-align:center;border-block:1px solid #c2cece} @media print{section{margin:0;break-after:page}section:last-child{break-after:auto}}</style>"""
    s+=page(1,'跨年变化')+"""<h1>同一批会议的投稿增速连续三年上升</h1>
    <p>在 2022–2026 届均有数据的 12 个会议中，投稿量同比增速的中位数从 <b>14.7% 升到 43.8%</b>。2024、2025、2026 届每年都有 11 个会议增长。2026 届的变化主要来自增速加快，12 个会议里有 9 个的增速高于上一届。</p>"""
    s+='<svg viewBox="0 0 668 137">'
    for i,r in enumerate(cohort):
        x=53+i*161
        y=106-1.78*r['median']
        s+=f'<rect x="{x}" width="82" y="{y}" height="{106-y}" fill="#006c75"/><text x="{x+41}" y="{y-7}" text-anchor="middle" font-weight="bold">{r["median"]:.1f}%</text><text x="{x+41}" y="125" text-anchor="middle">{r["year"]} 届</text>'
    s+='</svg><small>图 1　每年先计算各会议的同比增速，再取中位数。每个会议权重相同，不把转投稿当作独立论文加总。</small>'
    s+='<h2>各会同比增速与最新规模</h2>'
    rows=[]
    for v in cohort[0]['peers'].split('|'):
        d=data[v]
        rows.append([v]+[f'{100*(d[t]/d[t-1]-1):+.1f}%' for t in range(2023,2027)]+[f'{d[2026]:,}'])
    s+=table('会议 2023 2024 2025 2026 2026投稿量',rows)
    s+="""
    <h2>增长速度的分化</h2><p>2026 届 ICML 的增速从 27.8% 升至 97.6%，NDSS 则从 88.9% 放缓至 13.0%。IJCAI 是唯一连续两届投稿量下降的会议。2026 届比 2025 届少 171 篇，降幅小于前一届。</p>
    <h2>2027 届只能单独看</h2><p>ICLR 从 19,814 篇增至 42,762 篇（+115.8%），AAAI 从 23,680 篇增至 42,024 篇（+77.5%）。目前只有这两个会议有 2027 届统计，不能把它们接在上图末尾代表全体。</p>
    <small>原始面板含 18 个会议。ICCV、ECCV、NAACL、CCS、USENIX Security 和 KDD 缺少至少一个年度观测。ICLR 采用 Paper Copilot 公开记录，含撤稿和直接拒稿。NDSS 最近两届为进入评审的数量。各会口径详见英文稿末页。</small></section>"""
    s+=page(2,'联合拟合与检验')+"""<h1>加入事件后，拟合改善取决于时间窗口</h1>
    <p>取 6 个会议有确切截稿日期的 34 条记录，比较同一批数据。基准模型包含会议固定效应、届次年份固定效应和各会线性趋势。再加入 CVPR 限投、IJCAI 收费、ICLR 限投与 CCF 评级变化，以及工具发布日期。</p>
    <aside>ln Nᵢₜ = αᵢ + λₜ + bᵢ(t − 2024) + τᵀPᵢₜ + Σₖ θₖ 1[dᵢₜ − rₖ ≥ L] + εᵢₜ</aside>
    <small>P 表示会议事件。d 为全文截止日期，r 为工具发布日期，L 为至少提前的天数。工具包括 ChatGPT、GPT-4、Codex CLI、云端预览、正式开放和桌面应用。与其他项完全重合的变量无法单独估计。</small>"""
    s+='<svg viewBox="0 0 672 302">'
    for i,v in enumerate(['ICLR','ICML','NeurIPS','AAAI','IJCAI','CVPR']):
        g=[z for z in preds if z['venue']==v and z['model']=='tools90']
        s+=f'<g transform="translate({i%3*225},{i//3*151})"><text font-weight="bold" x="5" y="15">{v}</text>'
        def Y(n):return 122-100*log(n/3000)/log(16)
        for n in [5000,10000,20000,40000]:
            s+=f'<path d="M31 {Y(n)} H215" stroke="#dbe2e3"/><text x="2" y="{Y(n)+4}">{n//1000}k</text>'
        for t in range(21,28):
            s+=f'<text x="{34+29*(t-21)}" y="140" text-anchor="middle">{t}</text>'
        for key,col,ds in [('actual','#006c75','none'),('fitted','#be4c14','4 3')]:
            pts=[(34+29*(z['year']-2021),Y(z[key])) for z in g]
            s+=f'<polyline fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="{ds}" points="'+' '.join(f'{x},{y:.3f}' for x,y in pts)+'"/>'
            for x,y in pts:s+=f'<circle cx="{x}" cy="{y:.3f}" r="{2 if key=="actual" else 3.8}" stroke="{col}" fill="{col if key=="actual" else "none"}"/>'
        s+='</g>'
    s+='</svg><small>图 2　<b>青色实线为实际值</b>，<span style="color:#be4c14">橙色虚线为 90 天窗口的样本内拟合值</span>。横轴 21–27 代表 2021–2027 届，各图纵轴统一为对数刻度，k 表示千篇。数据缺失时不补值。</small>'
    labels=['基准模型','加会议事件','再加工具 · 0 天','再加工具 · 30 天','再加工具 · 90 天','再加工具 · 180 天']
    s+=table('模型 参数数 样本内RMSE 留一RMSE 留一绝对百分误差中位数',[[name,m['rank'],f"{m['rmse']:.3f}",f"{m['cv_rmse']:.3f}",f"{m['cv_median_ape']:.1f}%"] for name,m in zip(labels,metrics)])
    s+='''<small>RMSE 按自然对数计算，越低越好。逐次删去一条记录，用剩余记录拟合后估计该条。各规格只比较都能留出的 25 条。其余 9 条至少在一个模型里删去后无法估计，包括 2027 届两条记录。</small>
    <p><b>90 天窗口在本次比较中误差最低。</b>它用 34 条记录估计 24 个独立参数，且窗口是比较后挑选的。留一检验可以用较晚年份回推早年，不能验证预测下一年的能力。ICLR 升为 CCF A 与限投落在同一届，IJCAI 降级晚于 2026 届截稿，均无法单独估计评级效应。</p></section></html>'''
    (ROOT/'paper/brief.html').write_text(s)


if __name__=='__main__':
    from longitudinal import run
    from reproduce import load
    d=load()
    _,cohort,metrics,preds=run(d)
    write(d,cohort,metrics,preds)
