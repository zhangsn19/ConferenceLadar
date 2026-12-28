from effects import rows
from pathlib import Path
def table(head,body):
    return '<table><tr>'+''.join('<th>'+x+'</th>' for x in head.split('|'))+'</tr>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in r)+'</tr>' for r in body)+'</table>'
def f(x):return f'{float(x):+.3f}'
def pct(x):return f'{float(x):+.1f}%'
def num(x):return f'{float(x):.2f}'
data=rows('network_effects')
def find(v,k,s='accepted'):
    return next(r for r in data if r['venue']==v and r['metric']==k and r['scope']==s)
def label(r):return r['venue']+(' 投稿' if r['scope']=='all' else ' 录用')
parts=['''<!doctype html><html lang="zh"><meta charset="utf-8"><title>合著网络与投稿政策的效应量</title>
<style>@page{size:A4;margin:16mm 17mm}body{font:14px/1.65 "PingFang SC",sans-serif;color:#1b3440;margin:0}header{font:bold 13px Arial;color:#006c75;border-bottom:2px solid;padding-bottom:9px;letter-spacing:2px}h1{font: bold 27px "Songti SC";margin:16px 0 8px}p{margin:7px 0}h2{font-size:17px;margin:16px 0 6px}table{border-collapse:collapse;width:100%;font:13px/1.5 "PingFang SC";text-align:right;font-variant-numeric:tabular-nums}th,td{padding:4px 6px;border-bottom:1px solid #ccdadd}th{background:#e9f3f2}th:first-child,td:first-child{text-align:left}b,a{color:#006c75}small{display:block;color:#48616b;font-size:12px;margin-top:9px}section{break-before:page}*{-webkit-print-color-adjust:exact}</style>
<header>CONFERENCE LADAR　 /　 EFFECT SIZES　　　　　　　　　 01</header>
<h1>合作者增量的 88.2% 来自跨届共同作者群体之外</h1>
<p>固定 2024 和 2026 年均在 ICLR 投稿的 10,777 个账号。每人平均合作者数从 8.25 增至 17.02，净增 8.78 人。其中 7.74 人来自只在一届出现的账号。这类账号可能在其他年份或其他会议发过论文。</p>
<h2>同一批作者的合作者数变化</h2>''']
metrics=['all_partners','within_returners','outside_returners']
parts.append(table('合作者范围|2024|2026|平均差|差值中位数|人数上升占比|配对 d<sub>z</sub>',[[n,num(r['y2024']),num(r['y2026']),num(r['delta']),r['median_difference'],pct(r['increased_pct'])[1:],f(r['effect'])] for n,k in zip(['全部','两届均出现','只在一届出现'],metrics) for r in [find('ICLR',k,'all')]]))
parts.append('<p>群体内部合作者数的变化中位数为零，42.4% 的账号增加，39.9% 减少。群体外合作者数则有 75.4% 的账号增加，说明这一变化覆盖了多数回归作者。</p><h2>ICLR 投稿网络的整体变化</h2>')
parts.append(table('指标|2024|2026|绝对差|相对变化|标准化效应',[[n,num(r['y2024']),num(r['y2026']),num(r['delta']),pct(r['relative_pct']),r['standard']+' '+f(r['effect']) if r['effect'] else '—'] for n,k in zip(['团队人数','平均合作者数','最大连通分量 %','多篇投稿账号 %','同年重复合作对 %'],['team','degree','giant','multi','repeat']) for r in [find('ICLR',k,'all')]]))
parts.append('''<small>比例的绝对差以百分点计。该表涵盖各届全部可用账号。论文数增加 175.7%，账号数增加 186.3%，合著组合增加 319.5%。按团队人数配平论文数后，最大连通分量占比变化中位数为 −18.1 个百分点。抽样可能切断连接。</small>
<h2>三大会录用论文中的配对效应量</h2>''')
parts.append(table('会议|两届均录用账号|全部 d<sub>z</sub>|群体内 d<sub>z</sub>|群体外 d<sub>z</sub>|团队人数 d',[[v,find(v,metrics[0])['paired_n']]+[f(find(v,k)['effect']) for k in metrics+['team']] for v in ['ICLR','ICML','NeurIPS']]))
parts.append('''<p>三大会群体外合作均有增长。ICML 和 NeurIPS 的群体内合作有所减少，ICLR 接近不变。各会议分别固定作者，录用样本受审稿筛选影响。</p>
<small>配对 d<sub>z</sub> 为个人变化均值除以变化的样本标准差。团队人数采用合并标准差计算 Cohen’s d。比例采用 Cohen’s h，即两期比例经反正弦平方根变换后差值的两倍。不同统计量不能直接相加。合作者共享论文，因此这些是描述性效应量。</small>
<section><header>CONFERENCE LADAR　 /　 EFFECT SIZES　　　　　　　　　 02</header>
<h1>作者更常回归，原有组合的延续率略降</h1>
<p>比较两个两年窗口。回归率以首届所有账号为分母，组合延续率只看两个成员都回归的原有合著组合。两期样本的账号覆盖率不同，结果可能部分受数据完整性影响。</p>''')
parts.append(table('ICLR 投稿|2022–24|2024–26|百分点差|相对变化|h',[[n,num(r['early'])+'%',num(r['late'])+'%',num(r['delta_pp']),pct(r['relative_pct']),f(r['h'])] for n,r in zip(['账号回归率','组合延续率'],rows('network_window_effects'))]))
parts.append('<h2>投稿政策与投稿量的相对变化</h2><p>以会议和年份固定效应及相对线性趋势估计政策首届的投稿量偏差。百分比为 100 × (exp(τ) − 1)。</p>')
parts.append(table('会议|首届|对照会议数|估计变化|95% 区间',[[r['event'].replace('_OA',' 备选来源'),r['cutoff'],r['n_peers'],pct(r['pct']),pct(r['lower95'])+' 至 '+pct(r['upper95'])] for r in rows('fixed_effects') if r['design']=='main']))
parts.append('''<small>NDSS 和 S&P 首次执行年份有待确认。仅 S&P 名义区间未跨零，未做多重比较校正。每个模型仅有两项残差自由度。ICLR 与 CCF 升级同期，IJCAI 降级后的观察不足，两者均无法单独估计。</small>
<h2>工具发布事件对模型拟合的增量</h2>
<p>偏 R² 表示加入该组变量后消除的原模型残差平方和比例。留一误差使用各模型共同可检验的 25 条记录，负值表示改善。工具窗口按发布距截止日的最少天数定义。</p>''')
parts.append(table('加入变量|比较模型|偏 R²|留一 RMSE 变化|相对基准变化',[[n,'基准' if r['reference']=='base' else '含政策',num(r['partial_r2']),pct(r['cv_rmse_change_pct']),pct(r['vs_base_cv_pct'])] for n,r in zip(['政策组','工具组 0 天','工具组 30 天','工具组 90 天','工具组 180 天'],rows('network_model_effects'))]))
parts.append('''<p>只有 90 天窗口降低留一误差。该窗口经过事后选择，多个发布时间与年份效应或其他事件重合，无法据此把增量归给某个工具。</p>
<small>来源为 <a href="https://github.com/papercopilot/paperlists/tree/c9e8ea38d659b1bac5afd31e1c21d8054ec6d4f9">Paper Copilot 快照</a>与<a href="https://github.com/zhangsn19/ConferenceLadar">会议政策数据库</a>。按主会论文 ID 去重，保留作者均有独立 OpenReview ID 的记录。ICLR 投稿含撤稿及初筛拒稿，2024 年可用 7,186 / 7,404 篇，2026 年为 19,813 / 19,814 篇。2025 年无稳定 ID，2027 年无公开作者，无法估计限投对合著网络的影响。</small></section></html>''')
Path('paper/effects.html').write_text(''.join(parts))
