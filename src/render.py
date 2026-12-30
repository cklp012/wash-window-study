from pathlib import Path
import csv
import html
import json
import os
import sys

os.chdir(Path(__file__).resolve().parents[1])
R=json.loads(Path('data/model.json').read_text('utf8'))
sources=list(csv.DictReader(open('raw/sources.csv',encoding='utf-8-sig')))
if '--web-only' not in sys.argv:
    from report import write_report
    Path('report').mkdir(exist_ok=True)
    write_report(R, sources, 'report/洗衣时段与出海需求.docx')
with open('data/daily.csv', encoding='utf-8-sig', newline='') as source:
    days = [[r['day'], float(r['best_hour']), float(r['gap_p'])]
            for r in csv.DictReader(source) if r['area'] == 'C']

def web_section(index, title, body):
    return f'<section id="s{index}"><h2>{title}</h2>{body}</section>'

def web_table(rows):
    result = []
    for index, row in enumerate(rows):
        tag = 'th' if index == 0 else 'td'
        result.append('<tr>' + ''.join(f'<{tag}>{html.escape(str(value))}</{tag}>' for value in row) + '</tr>')
    return '<div class="scroll"><table>' + ''.join(result) + '</table></div>'

labels = {'A':'东部 A','C':'伦敦 C','H':'南部 H'}
regions = [[labels[k], f"{v['evening_p']:.2f}", f"{v['best_p']:.2f}"] for k,v in R['areas'].items()]
references = ''.join(f'<a class="source" href="{item["网址"]}">{item["编号"]}　{item["来源"]} ↗</a>'
                     for item in sources)
metrics = [[R['methods'][method], *[f'{v:.3f}' for v in scores.values()]]
           for method,scores in R['errors'].items()]
scenarios = [[a['name'], f'£{a["price"]}', f'{a["rate"]}%', a['weekly'], f'£{a["annual"]:.2f}',
              f'{a["years"]:.2f}', a['units']] for a in R['sc']]
base = R['sc'][1]
web = [
    web_section(0, '英国的动态电价',
        '<p>2018 年，Octopus Energy 推出按半小时计价的 Agile 套餐。2022 年能源危机期间，英国有关“什么时候用电便宜”的搜索增多。[1–3,14] 使用智能分时套餐的家庭需要智能电表，并分享半小时用电数据。[13]</p>'),
    web_section(1, '试销地区和目标家庭',
        '<p>三个区里，傍晚六点洗一桶衣服平均要花 19 到 20 便士，挑便宜的时候洗只要 9 便士左右。三地相差不大，我们选人口密集的伦敦，方便在同一个社区找到试用家庭。[4,12]</p>'
        + web_table([['电价区','18:00 开洗','当天最低成本']] + regions)
        + '<small>单位为便士/次，取 699 天的平均值。</small>'
        + '<p>英国能源监管机构委托 Ipsos 调查了 4,385 名消费者。在有洗衣机的家庭中，21% 已经只在低谷洗衣，40% 在高峰洗衣并愿意把超过四分之一的洗衣改到低谷。试用先找后一组里白天有人在家的家庭。[7,15]</p>'
        + f'<p>按伦敦家庭总数 {R["households"]:,} 户，套用调查中的动态套餐占比 3%、洗衣设备使用率 88% 和上述 40% 的比例，潜在市场约为 {R["pool"]:,} 户。这里包括各品牌动态套餐，试销前还需按邮编和套餐筛选。[5,15]</p>'),
    web_section(2, '电费计算和预测误差',
        f'<p>我们把一次洗衣按两小时、0.6 度电计算，从早上八点起，每隔半小时试算一次，最晚晚上八点开机。这样一天有 25 种选择。伦敦有 {R["midday_days"]} 天的最低成本起点落在 11 时至 14 时。[4]</p>'
        + '<img src="figures/history.png?v=20261230" alt="伦敦月均单次节省额和预测值，末端为12月预测"><small>假设中午组和晚间组各占一半。竖线分隔选模期和检验期，菱形为 2026 年 12 月预测。电价来自 Octopus Energy。</small>'
        + web_table([['方法','选模 MAE','选模 RMSE','检验 MAE','检验 RMSE']]+metrics)
        + '<small>单位为便士/次。MAE 是平均绝对误差，RMSE 是均方根误差。</small>'
        + f'<p>每月只用此前数据预测下一个月。按 2025 年 4 至 12 月的 MAE 选出等权组合，固定权重后检验 2026 年 1 至 11 月。前三月均值法在检验期的 MAE 低约 0.03 便士。12 月沿用选模规则，将上月值和前三月均值各取一半，预计每次省 {R["f"]:.2f} 便士。</p>'),
    web_section(3, '同类产品与磁贴设计',
        web_table([['替代品','英国价格','主要用途'],['Agile Watcher','£0.99 买断','手机提醒低价时段，英区评分 4.5/5 [8]'],
                   ['Glow 显示器','£79.99','查看家庭实时用量 [9]'],['Agile Pricing','基础版免费','邮件通知便宜时段 [10]']])
        + '<p>磁贴适合几个人共用一台洗衣机的家庭。平日和周末可以分别设置在家时间。屏上显示几点开洗、几点洗完，谁接下这桶衣服就按一下“已安排”。</p>'),
    web_section(4, '试销建议',
        web_table([['情景','售价','意向上限','次/周','年省','回收期（年）','月销量（套）']]+scenarios)
        + f'<small>2026 年 12 月固定情景，按每月一万户看到商品估算。</small><p>基准情景下，一年约省 £{base["annual"]:.2f}，按 £15 售价计算，静态回收期为 {base["years"]:.2f} 年。单独降价至 £12，预计月销从 {base["units"]} 套增至 {R["sensitivity"][0]["units"]} 套，两档销售额都约为 £1,370。</p>'
        + '<p>国内厂家可先在同一社区记录两周洗衣习惯，再分组试用手机提醒和磁贴四周。比较实际错峰次数、节省额和按标价付款的比例，再根据每套配送成本决定下一批产量。</p>'),
    web_section(5, '资料来源',
        '<details><summary>查看文献与数据链接</summary>' + references
        + '<a href="raw/sources.csv">来源清单与使用说明（CSV）</a><br><a href="研究过程记录.pdf">研究过程记录（PDF）</a>　<a href="data/checksums.csv">数据文件校验清单（CSV）</a></details>'),
]
page=Path('src/layout.html').read_text('utf8').replace('{{chapters}}',''.join(web)).replace('{{model}}',json.dumps(R,ensure_ascii=False))
Path('index.html').write_text(page.replace('{{days}}',json.dumps(days)),encoding='utf8')
