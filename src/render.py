from pathlib import Path
import os,json,csv,html,base64
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
os.chdir(Path(__file__).resolve().parents[1])
R=json.loads(Path('data/model.json').read_text('utf8'))
sources=list(csv.DictReader(open('raw/sources.csv',encoding='utf-8-sig')))
import sys
if '--web-only' not in sys.argv:
    from report import write_report
    write_report(R, sources, 'report/洗衣时段与出海需求.docx')
with open('data/daily.csv', encoding='utf-8-sig', newline='') as source:
    days = [[r['day'], float(r['best_hour']), float(r['gap_p'])]
            for r in csv.DictReader(source) if r['area'] == 'C']

# The web edition is a short presentation; the full argument stays in the report.
def web_section(index, title, body):
    return f'<section id="s{index}"><h2>{title}</h2>{body}</section>'

def web_table(rows):
    result = []
    for index, row in enumerate(rows):
        tag = 'th' if index == 0 else 'td'
        result.append('<tr>' + ''.join(f'<{tag}>{html.escape(str(value))}</{tag}>' for value in row) + '</tr>')
    return '<div class="scroll"><table>' + ''.join(result) + '</table></div>'

regions = [[key, f"{value['evening_p']:.2f}", f"{value['best_p']:.2f}"]
           for key, value in R['areas'].items()]
references = ''.join(f'<a class="source" href="{item["网址"]}">{item["编号"]}　{item["来源"]} ↗</a>'
                     for item in sources)
web = [
    web_section(0, '研究背景',
        '<p>2022 年能源危机期间，英国有关“什么时候用电便宜”的搜索增多。[1–3] 对家里轮流洗衣服的人来说，查到便宜时段后，还得告诉下一个开洗衣机的人。我们考虑让国内厂家把这个时间做成一块磁贴，放在洗衣机旁，谁来洗都能看到。</p>'),
    web_section(1, '试销地区和目标家庭',
        '<p>三个区里，傍晚六点洗一桶衣服平均要花 19 到 20 便士，挑便宜的时候洗只要 9 便士左右。三地相差不大，我们选人口密集的伦敦，方便在同一个社区找到试用家庭。[4、12]</p>'
        + web_table([['电价区','18:00 开洗','当天最低成本']] + regions)
        + '<small>A 为东部，C 为伦敦，H 为南部。单位为便士/次，取 699 天的平均值。</small>'
        + '<p>伦敦约有 342 万户家庭。[5] 英国能源监管机构调查了家里有洗衣机的用户。其中 54% 已经把至少四分之一的洗衣安排在非高峰时段，或愿意这么做。[7] 试用可以先找那些平时傍晚洗衣、白天也有人在家的动态电价用户。</p>'),
    web_section(2, '电费计算和预测误差',
        '<p>我们把一次洗衣按两小时、0.6 度电计算，从早上八点起，每隔半小时试算一次，最晚晚上八点开机。这样一天有 25 种选择。挑出最便宜的一次，再和中午或傍晚开机的电费比较。[4]</p>'
        + '<img src="figures/history.png" alt="伦敦每月平均单次节省与事前预测对照"><small>伦敦，每次洗衣可省的便士数。假设一半家庭原本中午洗，另一半原本傍晚洗。数据来自 Octopus Energy。</small>'
        + '<p>我们用上个月每桶衣服省下的电费来估计下个月。对照 2026 年 1 至 11 月的实际报价，每桶平均相差 1.37 便士。取前三个月的平均值来估计，差距缩小到 1.18 便士。</p>'),
    web_section(3, '同类产品与磁贴设计',
        web_table([['替代品','英国价格','主要用途'],['Agile Watcher','£0.99 买断','手机提醒低价时段 [8]'],
                   ['Glow 显示器','£79.99','查看家庭实时用量 [9]'],['Agile Pricing','基础版免费','邮件通知便宜时段 [10]']])
        + '<p>手机软件已经能提醒用户什么时候电价低。磁贴适合几个人共用一台洗衣机的家庭：屏上写着几点开洗、几点洗完。谁接下这桶衣服，就按一下“已安排”，家里其他人一看就知道。</p>'),
    web_section(4, '结论',
        '<p>按 2026 年 12 月的基准估算，每周有两次洗衣能改时间，一年约省 £6。一块磁贴卖 £15，大概要用两年半才能从电费里省回来。平时就习惯中午洗衣的家庭，用得更久才划算。</p>'
        + '<p>国内厂家可以先做一小批样品，请同一个社区的家庭试用。一组用手机提醒，一组用磁贴，连续四周记下实际开洗时间。试用结束后按标价接受订购，再用订单量和每套配送成本决定下一批做多少。</p>'),
    web_section(5, '资料来源',
        '<p>电价来自 Octopus Energy，家庭与消费资料来自 ONS 和 Ofgem。数据核查时间为 2026 年 12 月 29 日。</p>'
        + '<details><summary>查看 13 项资料与原始链接</summary>' + references + '</details>'),
]
page=Path('src/layout.html').read_text('utf8').replace('<!--CHAPTERS-->',''.join(web)).replace('/*MODEL*/',json.dumps(R,ensure_ascii=False))
Path('index.html').write_text(page.replace('/*DAYS*/',json.dumps(days)),encoding='utf8')
