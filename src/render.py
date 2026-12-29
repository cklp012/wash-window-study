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
S=[]
def chapter(title,lead):
    S.append([title,lead,[]])
def p(t): S[-1][2].append(('p',t))
def table(head,rows): S[-1][2].append(('table',[head]+rows))
def sub(t): S[-1][2].append(('h',t))
chapter('一块磁贴能省下多少电费？','全球能源危机后，英国家庭洗衣时段提示器的出海需求研究')
p('2022 年欧洲能源危机让电费成为许多家庭每天要考虑的开支。对于半小时结算的家庭，同一桶衣服在傍晚洗和白天洗，账单会有多大区别？我们用三个供电区的实际报价，把这个问题换算成每次、每年能省下的英镑，再判断一件中国企业可以生产的小家电配件值不值得买。')
sub('从国际事件到厨房里的一个选择')
p('国际能源署将这轮危机追溯到 2021 年需求恢复与供应紧张，俄乌冲突加重了欧洲天然气供应压力。[1] Google 在 2022 年观察到英国“什么时间是非高峰电价”相关搜索升温；能源价格主题中，询问原因、方法或时间的搜索占比由一年前的约 10% 增至 25%。这是寻找省钱办法的信号，具体产品词的搜索量仍未知。[2–3]')
sub('研究对象与主要发现')
p(f'研究对象是伦敦 C 电价区内、已使用 Agile 动态套餐、有洗衣机且能在白天安排洗衣的家庭。产品是一块磁吸电子纸提示器，家庭成员经过洗衣机时就能看到当天合适的开洗时间。基准模型估计每周移动两次洗衣一年省 £{R["sc"][1][4]:.2f}，£15 售价约需 {15/R["sc"][1][4]:.1f} 年回收。单靠节电，较难支撑直接大批量出口。')
p('建议先把动态选时与“每天中午洗”的免费办法放在同一场试用中。只有家庭确实多移动了原本在晚间执行的任务，磁贴才有独立的购买理由。')
chapter('市场选择与消费者','先比较电价区，再确定哪些家庭真的有机会用上产品。')
table(['电价区','18时开洗成本¹','最优成本¹','混合习惯节省¹'],[[k+' · '+{'A':'东部','C':'伦敦','H':'南部'}[k],*[f'{v[key]:.2f}' for key in ['evening_p','best_p','gain']]] for k,v in R['areas'].items()])
p('¹ 单位为便士/次。三个区域采用同一套餐版本、同一日期和相同程序，共 699 天；混合习惯假定半数原在中午洗，半数在傍晚洗。来源为 Octopus 公开费率与本项目计算。[4]')
p('筛选先看单次可省金额：三个区域均超过 5 便士，最高与最低相差不足半便士。第二项看线下招募是否集中。伦敦人口密度为每平方公里 5,598 人，英格兰和威尔士最密的 20 个地方行政区都在伦敦。[12] 因而选伦敦做社区试销；若只追求每次省电收益，东部更合适。供电边界与行政边界有差异，试销须按邮编确认。')
sub('从总户数缩小到可触达家庭')
p('2021 年伦敦有 342.39 万户家庭；2023 年人口约 890 万，人均可支配收入 £35,361，高于英国的 £24,836。[5–6] 总收入只描述市场背景。真正影响 £15 是否划算的是每天的价差、家庭可挪动的洗衣次数，以及家里是否已经有人在用免费工具。')
p('Ofgem 对大不列颠 4,385 名居民用能消费者的调查显示，拥有洗衣机的家庭中，54% 已经或愿意把至少四分之一的洗衣挪到非高峰；49% 的受访者相信分时计价能省钱，但未使用者中只有 17% 打算转换。[7] 智能电表与半小时用量数据是智能分时套餐的重要条件。[13] 不把上述比例连乘推算伦敦用户：题目和分母不同。')
p('若伦敦家庭中符合套餐、家电与可调度条件的比例为 0.5%–2%（试算），潜在适配家庭约 1.71 万–6.85 万户。缺少分区套餐订户数，渠道按每月触达一万户合格且去重的家庭独立测算；这个规模需要合作方确认。')
chapter('用实际报价重排一桶衣服','数据覆盖 2025 年 1 月至 2026 年 11 月，共 100,656 条半小时费率。')
p('取 AGILE-24-10-01 的含税单价，保留负价。将 UTC 转成英国当地时间，每天只取 08:00–22:00，避免夏令时切换影响时段数。每个区域每天应有 28 个连续报价；程序检查重复时间、间隔和有效日数。三个区均取得 699 个完整日。报价来自同一合同版本，不能代表全部英国电价。')
p('设一次洗衣耗电 0.6 kWh，持续两小时，四个半小时平均耗电。枚举从 08:00 至 20:00 的 25 个起点，以四段均价乘 0.6 得到成本，取最小值。对照一组固定 18:00 开始，另一组固定 12:00 开始。相同的日固定费不影响差额。模型假定家庭在可选时段都能在家操作；实际加热阶段集中和在家时间受限都可能改变排序。')
p(f'伦敦的晚间组每次平均可省 {R["evening"]:.2f} 便士，中午组只剩 {R["noon"]:.2f} 便士。买家若已有午间洗衣习惯，显示器带来的额外回报很小。两组各占一半是假定结构；它比把所有家庭都当作晚高峰用户更适合作为试销起点。')
sub('滚动预测与留出检验')
p(f'按月汇总每次节省，比较上月值和前三月均值。2025 年 4–12 月选模期的平均绝对误差分别为 {R["train"]["previous"]:.2f} 和 {R["train"]["rolling3"]:.2f} 便士/次，故锁定上月法。2026 年 1–11 月逐月向前预测，两法误差分别为 {R["test"]["previous"]:.2f} 和 {R["test"]["rolling3"]:.2f}。留出期三月均值更稳，后续可增加观察期再决定是否切换。')
S[-1][2].append(('fig','图 1　伦敦混合习惯家庭每次洗衣的节省与事前预测。资料来源：[4]，作者计算。'))
chapter('竞品与产品取舍','从“查一张电价图”缩小到“家里谁负责开这一桶”。')
table(['替代品 / 价格','已有功能与反馈','对新品的约束'],[['Agile Watcher / £0.99','可选连续低价时段并提醒；英区 4.5/5，326 条评分。[8]','同类算法已经很便宜，必须验证实体共享的价值。'],['Glow / £79.99','实时显示用量，可接入智能表；商家展示的反馈肯定连接后的易用性。[9]','功能更广，需要配表；新品可只读取区域公开报价。'],['Agile Pricing / 免费或 £2.99/月','免费版提供时段邮件，付费版优化电池调度；来源未列可比评分。[10]','低频用户有免费替代，订阅不适合本产品。']])
p('2023 年已有用电子纸展示 Agile 价格直方图的个人原型。[11] 差异化集中在多人共用：提示器只显示可执行的开洗时段、预计可省金额和“已安排”状态。已有产品说明技术可行，公开样本未提供这种组合的大规模销量，潜在爆款仍是待检验的商业假设。')
sub('给供应商的具体设计')
p('以磁吸背板配可拆桌面支架，黑白电子纸显示“今天 13:30 开洗，15:30 前结束”。首次设置地区、程序长度及在家时间；每天联网刷新已公布报价。离线时保留日期并标为过期，避免误用昨天的时段。按一下大键可让其他家庭成员知道这桶衣服已有人安排。先做提示，不接管电器启动。')
p('首轮试价 £12、£15 和 £19。低价档测试可换纸卡的简化结构，高价档保留电子纸与自动刷新。纸卡需要手工抄写，试用时要分别记录漏填率。给中国供应商的首要询价项为屏幕、连接模块、背板与英国末端配送；取得报价后再核算贡献毛利。')
chapter('需求情景与进入决策','预测口径为 2026 年 12 月单月试销；销量按独立家庭每户一套估计。')
p(f'11 月实现的节省为 {R["f"]:.2f} 便士/次，以此预测下一月。年化收益 B＝每次节省×每周实际可移动次数×52÷100。条件销量＝合格触达户数×意向上限×min(1, B/售价)。后一个因子把一年内可回收的价格比例作为转化折扣。它是可替换的试销假设，未从成交数据拟合。')
table(['情景','售价 £','意向上限','周移次数','年省 £','月销量/套'],[[a,str(b),str(c)+'%',str(d),f'{e:.2f}',str(f)] for a,b,c,d,e,f in R['sc']])
p('三组均取一万户合格触达。基准下每触达 1,000 户约售 8 套；若售价从 £15 降到 £12，其余条件固定，条件销量从 80 增至 100 套，取整前销售额基本相同。在这段线性折扣区间，降价本身不能证明更赚钱。')
p('试销先从原本晚间开洗、白天有人在家的家庭招募。按原始洗衣习惯分层，随机分配免费手机提醒与磁贴提醒；记录两周基线和四周试用中的真实启动时间、程序耗电、漏洗次数及是否愿意按展示价付款。用同一日的实际报价计算增量节省，再用真实付费率替换意向上限。')
p('若磁贴相对手机没有提高可移动洗衣次数，停止电子纸批量采购；若 £15 档有真实订单，且扣除渠道、退货与配送后每套贡献为正，再扩到第二个社区。当前最值得验证的变量是有多少次洗衣真的从晚间挪走，而非还能否找到更便宜的半小时。')
chapter('参考资料与复现入口','数据获取与页面核查日期为 2026 年 12 月 29 日。点击条目可访问原始资料。')
for s in sources:S[-1][2].append(('link',(s['编号']+'　'+s['来源'],s['网址'])))
p('项目保留人口普查原表、来源卡、每日派生结果、月度回测与 Python 代码。报价接口未确认原始序列转载许可，按区域、套餐和时段重新请求即可复现。报价修订可能导致重跑结果略有差异。')
doc=Document()
section=doc.sections[0]
section.page_width,section.page_height=Cm(21),Cm(29.7)
section.top_margin,section.bottom_margin=Cm(2.1),Cm(1.85)
section.left_margin=section.right_margin=Cm(2.2)
section.header.paragraphs[0].text='大数据分析课程项目一　 /　 英国居民用电研究'
footer=section.footer.paragraphs[0]
footer.alignment=2
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
normal=doc.styles['Normal']
normal.font.name='宋体';normal.font.size=Pt(12)
normal._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体')
normal.paragraph_format.space_after=Pt(6);normal.paragraph_format.line_spacing=1.26
def addlink(par,title,url):
    link=OxmlElement('w:hyperlink');link.set(qn('r:id'),doc.part.relate_to(url,RT.HYPERLINK,is_external=True))
    run=par.add_run(title);run.font.color.rgb=RGBColor.from_string('126D66');link.append(run._r);par._p.append(link)
for i,(title,lead,blocks) in enumerate(S):
    if i:doc.add_page_break()
    doc.add_heading(title,1);doc.add_paragraph(lead)
    for kind,t in blocks:
        if kind=='p':doc.add_paragraph(t)
        elif kind=='h':doc.add_heading(t,2)
        elif kind=='fig':
            doc.add_picture('figures/history.png',width=Cm(16));doc.add_paragraph(t)
        elif kind=='link':
            addlink(doc.add_paragraph(),*t)
        else:
            grid=doc.add_table(rows=len(t),cols=len(t[0]))
            bord=OxmlElement('w:tblBorders')
            for side in ['top','bottom']:
                edge=OxmlElement('w:'+side);edge.set(qn('w:val'),'single');bord.append(edge)
            grid._tbl.tblPr.append(bord)
            for j,row in enumerate(t):
                for k,val in enumerate(row):
                    cell=grid.cell(j,k);cell.text=str(val)
                    if j==0:
                        b=OxmlElement('w:tcBorders');line=OxmlElement('w:bottom');line.set(qn('w:val'),'single');b.append(line);cell._tc.get_or_add_tcPr().append(b)
                    tag='td' if j else 'th'
import sys
if '--web-only' not in sys.argv:
    doc.save('report/洗衣时段与出海需求.docx')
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
