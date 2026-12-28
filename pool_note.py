from pathlib import Path
from effects import rows,median
def table(head,body):
    return '<table><tr>'+''.join('<th>'+x+'</th>' for x in head.split('|'))+'</tr>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in r)+'</tr>' for r in body)+'</table>'
d={(x['panel'],x['metric']):x for x in rows('network_pool_effects')}
p=['ID3','Name8']
parts=[Path('paper/effects.html').read_text().split('<header>')[0].replace('合著网络与投稿政策的效应量','跨会议合著网络'),'''<header>CONFERENCE LADAR　 /　 2024 → 2026　　　　　　　　　01</header>
<h1>跨会合并后，合作者增加主要来自哪里？</h1>
<p>三大会中，两年都发表的 13,437 个作者账号平均多了 <b>6.13 位</b>合作者，其中 5.71 位来自仅在一年出现的账号，占净增量的 <b>93.1%</b>。扩展到八会，按姓名估计的占比为 <b>70.9%</b>。两组都显示合作范围扩大，但扩大多少取决于论文数量和作者匹配方法。</p>
<h2>两年均出现的作者，平均每人有多少位合作者？</h2>''']
labels=['三会 ID','八会姓名']
parts.append(table('样本|合作者范围|2024|2026|人均变化|配对 d<sub>z</sub>|增加者占比',[[label,n]+[f"{float(r[k]):.2f}" for k in ['y2024','y2026','difference']]+[f"{float(r['effect']):+.3f}",f"{float(r['increase_pct']):.1f}%"] for label,panel in zip(labels,p) for n,key in zip(['全部','两年均出现','仅一年出现'],['all','inside','outside']) for r in [d[panel,key]]]))
parts.append('''<small>按年份先合并各会录用记录。同一作者对每年只计一次，合作者可以来自任何入样会议。配对效应量为个人变化均值除以变化的样本标准差。群体外指只在一年出现的账号或姓名，不能据此认定为科研新人或首次合作。</small>
<h2>论文数和团队人数相同时，结果怎样？</h2>
<p>第一种检验把每个会议、每种团队人数的论文数配平，重复抽样 30 次，每次重新确定两年都出现的作者。群体外合作效应缩小到接近零。两年论文量差异很大，抽样会移除合作关系，也会改变谁被识别为回归作者。</p>''')
b=rows('network_pool_balanced')
parts.append(table('样本|每年篇数|全量外部 d<sub>z</sub>|配平后中位数|30 次范围',[[l,r[0]['papers_each'],f"{float(d[k,'outside']['effect']):.3f}",f'{median(a):+.3f}',f'{min(a):+.3f} 至 {max(a):+.3f}'] for l,k in zip(labels,p) for r in [[x for x in b if x['panel']==k]] for a in [[float(x['dz_outside']) for x in r]]]))
parts.append('''<p>第二种检验保留完整网络，只比较个人两年发文篇数相同、每篇团队人数也一一对应的作者。三会 691 个账号平均少了 0.64 位群体内搭档，多了 0.63 位群体外搭档。八会 826 个姓名对应的变化为 −0.46 和 +0.47。两组的合作者总数几乎不变。</p>
<small>第二种检验只覆盖约 4%–5% 的回归作者。群体外可选搭档也随会议扩张而增加。现有结果支持合作对象构成变化，无法确认个人偏好、限投政策或工具使用产生了这一变化。</small>
<section><header>CONFERENCE LADAR　 /　 样本与核验　　　　　　　　　02</header>
<h1>逐会追踪会漏掉三分之一的回归账号</h1>
<p>在三大会 13,437 个回归账号中，4,570 个（34.0%）在两年发表的会议完全不同。若要求作者在同一会议再次发表，这些账号就会被漏掉。八会按姓名计为 7,370 / 19,339（38.1%）。</p>
<h2>纳入的录用记录数　　点击会议可查看来源</h2>''')
src=rows('network_pool_sources')
parts.append(table('会议|2024 姓名|2026 姓名|2024 ID|2026 ID',[[f'<a href="{r[1]["url"]}">{v}</a>']+[f'<a href="{x["url"]}">{x[k]}</a>' if int(x[k]) else '—' for k in ['name_papers','id_papers'] for x in r] for v in dict.fromkeys(x['venue'] for x in src) for r in [[x for x in src if x['venue']==v and x['year']!='2022']]]+[['合计','12,537','26,037','8,647','19,588']]))
parts.append('''<small>三大会取 Paper Copilot 主会录用标记，ACL 取长短文，EMNLP 取主卷，IJCAI 取主轨及综述轨之前的专题研究轨，安全会议取公开录用或技术报告名单。按论文记录合并，未做跨会文本查重。没有将 ICLR 拒稿或撤稿混入录用样本。</small>
<h2>网络规模和结构</h2>''')
parts.append(table('指标|三会 ID　2024 → 2026|八会姓名　2024 → 2026',[[n]+[f"{float(d[i,k]['y2024']):,.2f} → {float(d[i,k]['y2026']):,.2f}" if k not in ('nodes','edges') else f"{int(d[i,k]['y2024']):,} → {int(d[i,k]['y2026']):,}" for i in p] for n,k in zip(['作者标识数','合著组合数','平均团队人数','最大连通分量 %','多篇发表作者 %','同年重复合作对 %'],['nodes','edges','team','giant','multi','repeat'])]))
parts.append('''<p>限制为三大会同一批可同时匹配 ID 和姓名的论文，群体外净增占比从 ID 的 93.2% 变为姓名的 78.6%。同名和异名会扭曲估计，三会与八会之间的差异不能全部归因于会议范围。</p>
<small>三会姓名样本中，2022–24 至 2024–26 的作者回归率从 49.4% 升至 55.3%，双方均回归的旧合作对再次合写的比例从 34.8% 降至 28.0%。ICML 2022 缺失统一 ID。网络只覆盖所列会议，投稿政策回归仍使用原会议年度面板。</small></section></html>''')
Path('paper/pooled.html').write_text(''.join(parts))
