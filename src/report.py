from datetime import datetime, timezone
import csv
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Cm, Pt, RGBColor


def write_report(r, sources, path):
    doc = Document()
    doc.core_properties.title = '英国动态电价下家用洗衣时段提示器的市场需求分析'
    doc.core_properties.subject = '以伦敦家庭为例'
    doc.core_properties.author = '大数据分析课程项目一'
    doc.core_properties.comments = ''
    doc.core_properties.created = doc.core_properties.modified = datetime.now(timezone.utc)
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.6)
    section.top_margin, section.bottom_margin = Cm(2.4), Cm(2.2)
    section.header_distance = section.footer_distance = Cm(1.2)

    def font(style, size, east='宋体', bold=False):
        style.font.name = 'Times New Roman'
        style.font.size, style.font.bold = Pt(size), bold
        style.font.color.rgb = RGBColor.from_string('181818')
        fonts = style._element.get_or_add_rPr().rFonts
        for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme']:
            fonts.attrib.pop(qn('w:'+key), None)
        fonts.set(qn('w:eastAsia'), east)

    normal = doc.styles['Normal']
    font(normal, 12)
    pf = normal.paragraph_format
    pf.line_spacing, pf.space_after = 1.45, Pt(5)
    for level, size in [(1,15),(2,12)]:
        st = doc.styles[f'Heading {level}']
        font(st, size, '黑体', True)
        st.paragraph_format.space_before = Pt(9)
        st.paragraph_format.space_after = Pt(5)
    h = section.header.paragraphs[0]
    font(h.add_run('大数据分析课程项目一　　英国动态电价与家庭用电'), 9)
    footer = section.footer.paragraphs[0]
    footer.alignment = Align.CENTER
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'),'PAGE')
    footer._p.append(field)

    def body(text):
        p = doc.add_paragraph(text)
        p.alignment = Align.JUSTIFY
        p.paragraph_format.first_line_indent = Pt(24)
        return p

    def line(text, size=10.5, center=False, bold=False, east='宋体'):
        p = doc.add_paragraph()
        font(p.add_run(text), size, east, bold)
        if center:
            p.alignment = Align.CENTER
        p.paragraph_format.space_after = Pt(4)
        return p

    def heading(text, level=1):
        doc.add_heading(text, level)

    def new(text):
        doc.add_page_break()
        heading(text)

    def table(title, header, rows, note, widths):
        line(title, center=True, bold=True).paragraph_format.keep_with_next = True
        grid = doc.add_table(rows=0,cols=len(header))
        grid.autofit = False
        borders = OxmlElement('w:tblBorders')
        for side in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
            rule = OxmlElement('w:' + side)
            visible = side in ('top', 'bottom')
            rule.set(qn('w:val'), 'single' if visible else 'nil')
            if visible:
                rule.set(qn('w:sz'), '12')
                rule.set(qn('w:color'), '000000')
            borders.append(rule)
        grid._tbl.tblPr.append(borders)
        for col,w in zip(grid.columns,widths):
            col.width = Cm(w)
        for j,row in enumerate([header]+rows):
            cells=grid.add_row().cells
            for cell,val,w in zip(cells,row,widths):
                cell.width = Cm(w)
                p = cell.paragraphs[0]
                font(p.add_run(str(val)),10.5,bold=j==0)
                p.paragraph_format.space_after = p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.line_spacing = 1.18
                if j == 0:
                    borders = OxmlElement('w:tcBorders')
                    rule = OxmlElement('w:bottom')
                    rule.set(qn('w:val'), 'single')
                    rule.set(qn('w:sz'), '6')
                    rule.set(qn('w:color'), '000000')
                    borders.append(rule)
                    cell._tc.get_or_add_tcPr().append(borders)
        line(note,9)

    line('英国动态电价下家用洗衣时段提示器的市场需求分析',18,True,True,'黑体')
    line('——以伦敦家庭为例',14,True)
    line('大数据分析课程项目一　　2026 年 12 月',10.5,True)
    heading('摘要',2)
    body(f'洗衣程序持续约两小时，家庭能否从动态电价中受益，取决于原来的开机时间和可调整的时段。本文整理英国三个供电区连续 699 天的半小时电价，逐日比较 25 个开机时点，并用月度平均节省额估计洗衣提示器的回收期。伦敦地区原在 18 时开机的家庭，每次调整平均可省 {r["evening"]:.2f} 便士；原在 12 时开机的家庭仅省 {r["noon"]:.2f} 便士。按两类家庭各占一半、每周调整两次估算，售价 15 英镑的提示器约需两年半收回购置费用。首轮试销宜选择平时傍晚洗衣、白天也能使用洗衣机的家庭。')
    line('关键词　动态电价；家庭用电；时段选择；市场需求',10.5)
    heading('1　研究背景')
    body('国际能源署指出，2021 年全球能源需求回升，欧洲天然气供应趋紧，随后俄乌冲突进一步推高能源价格[1]。2022 年，英国关于“什么时候用电便宜”的搜索增加。与能源价格有关的搜索中，询问原因、方法或时间的比例从一年前的约 10% 上升到 25%[2–3]。对采用半小时计价的家庭，选择开机时间是调整电费的一种直接办法。')
    body('本研究考察一种供中国小家电企业开发的磁吸式洗衣提示器。它读取本地次日电价，显示洗衣开始和结束时间，供家庭成员共同查看。以下依次比较试销地区、测算家庭可能省下的电费，再将这笔收益与同类工具的售价比较。')

    new('2　目标市场和消费群体')
    heading('2.1　三个供电区的比较',2)
    body('样本包括东部（A）、伦敦（C）和南部（H）三个供电区。先比较各区居民调整一次洗衣所能节省的电费，再考虑社区试销招募和配送的便利程度。')
    names = {'A':'东部','C':'伦敦','H':'南部'}
    with open('data/regions.csv', encoding='utf-8-sig', newline='') as region_file:
        rows = [[names[v['area']], *[f'{float(v[x]):.2f}' for x in
                 ('evening_p', 'best_p', 'gap_p', 'gain')]]
                for v in csv.DictReader(region_file)]
    table('表 1　三地洗衣成本与调整收益（便士/次）',['供电区','18 时开洗','最低成本','晚间组节省','两组平均节省'],rows,'资料来源：Octopus Energy[4]，按日计算后取均值。两组分别在 12 时和 18 时开机，权重各为 50%。',[2.5,3.0,3.0,3.4,3.8])
    body('东部的两组平均节省额最高，伦敦最低，两地每次相差约 0.33 便士。伦敦每平方公里有 5,598 名居民，英格兰和威尔士人口最密的 20 个地方行政区均位于伦敦[12]。考虑到首轮需要在同一社区跟踪使用情况，选择伦敦 C 区，按家庭邮编核对适用费率。')
    heading('2.2　家庭规模与用电习惯',2)
    body('2021 年伦敦约有 342.39 万户家庭[5]。2023 年，伦敦人口约 890 万，人均可支配收入为 35,361 英镑，高于英国平均的 24,836 英镑[6]。对十几英镑的家用配件，价格能否被接受，还要结合一户人家每周有几次洗衣可以改时间。')
    body('Ofgem 对大不列颠 4,385 名家庭用能消费者的调查显示，有洗衣机的家庭中，54% 已将至少四分之一的洗衣改到非高峰时段，或愿意作此调整。受访者中有 49% 认为分时电价能省钱，尚未使用分时套餐的人中有 17% 打算转入[7]。智能电表和半小时用量数据支持此类套餐的结算[13]。')
    body('目标家庭需同时满足三项条件：使用动态电价、有洗衣机、白天可以安排洗衣。若这类家庭占伦敦总户数的 0.5% 至 2%（情景设定），对应约 1.71 万至 6.85 万户。试销时可进一步按原来在中午还是傍晚洗衣分组。')

    new('3　电费测算与历史检验')
    heading('3.1　样本与计算方法',2)
    body('从 Octopus Energy 接口取得 AGILE-24-10-01 套餐的含税单价[4]。2025 年 1 月至 2026 年 11 月，三个区域共 100,656 条半小时报价。时间统一换算为英国当地时间，保留负电价。各区均有 699 个完整日，每天从 08:00 至 22:00 有 28 个连续报价。')
    body('设每次洗衣耗电 0.6 度，两小时内均匀用电。每个候选时段的费用等于四段电价的均值乘以 0.6。从 08:00 起每半小时选择一个起点，最晚 20:00 开机，逐日取 25 个时段中的最低费用。用 12:00 或 18:00 开机的费用减去最低费用，即得相应家庭每次可能省下的金额。')
    heading('3.2　预测与实测结果',2)
    body(f'按月汇总伦敦两类家庭的平均节省额。以 2025 年 4 至 12 月选模，上月值法和前三月均值法的平均绝对误差分别为 {r["train"]["previous"]:.2f} 和 {r["train"]["rolling3"]:.2f} 便士/次，据此采用上月值法。逐月检验 2026 年 1 至 11 月，两种方法的误差分别为 {r["test"]["previous"]:.2f} 和 {r["test"]["rolling3"]:.2f} 便士/次。前三月均值法在这段检验期内表现更好。')
    p=doc.add_paragraph()
    p.alignment=Align.CENTER
    p.add_run().add_picture('figures/history.png',width=Cm(15.4))
    line('图 1　伦敦每月单次洗衣节省额及其预测值',center=True,bold=True)
    line('资料来源：根据半小时报价[4]计算。虚线表示按上月值作出的预测，竖线右侧为留出检验期。',9)

    new('4　竞品比较与产品设计')
    heading('4.1　已有工具的价格和用途',2)
    body('选择手机应用、家庭用电显示器和邮件订阅服务作为比较对象。这三类工具都能帮助家庭了解电价，但查看位置、使用人数和付费方式不同。')
    table('表 2　英国市场上可替代洗衣提示器的三类工具',['产品','价格','主要功能与用户反馈'],[
        ['Agile Watcher','0.99 英镑/次买断','查找连续低价时段，提供手机提醒。英区商店 326 条评分，均分 4.5/5。'],
        ['Glow 显示器','79.99 英镑','接入智能电表并显示实时用量。商家展示的用户反馈提到，完成连接后操作方便。'],
        ['Agile Pricing','基础版免费；订阅版 2.99 英镑/月','免费版通过邮件告知低价时段，订阅版可进一步安排电池充放电。']
    ],'资料来源：英国应用商店及产品页面[8–10]，2026 年 12 月 29 日查阅。',[3.4,3.6,8.7])
    body('2023 年已有爱好者将 Agile 电价图表放到电子纸屏幕上[11]。对习惯看手机的人，0.99 英镑的应用已能提供洗衣所需的时段提醒。实体产品更适合几个人轮流使用一台洗衣机的家庭，共用一块屏幕可以少一次转告。')
    heading('4.2　磁贴的使用方式',2)
    body('用户首次设置邮编、在家时间和常用程序时长。磁贴每天读取公布的电价，在电子纸屏上写出开洗和结束时间。准备洗衣的人按下“已安排”，其他人经过洗衣机时就知道这项家务已有安排。屏幕保留报价日期，断网时标明上次更新时间。')
    body('样品采用磁吸背板，非金属表面可使用桌面支架。首轮可同时试用手写时段纸卡与自动更新的电子纸款，记录手工更新遗漏的次数。国内供应商据此判断电子纸和联网模块带来的额外成本是否值得承担。')

    new('5　销量情景与试销建议')
    heading('5.1　售价、回收期与条件销量',2)
    body(f'以 2026 年 11 月每次平均节省的 {r["f"]:.2f} 便士估计 12 月。记每次节省额为 g（便士），每周可调整次数为 w，售价为 P（英镑），则每户年节省额 B＝52wg/100。设当月有 N 户合格家庭看到产品，其中愿意考虑购买的比例为 r。用一年节省额占售价的比例作购买折扣，上限取 1。')
    line('预计销量 Q ＝ N × r × min(1, B/P)',12,True)
    table('表 3　伦敦单月试销情景（2026 年 12 月）',['情景','售价/英镑','意向上限','周调整次数','年省/英镑','月销量/套'],[[a,str(b),str(c)+'%',d,f'{e:.2f}',f] for a,b,c,d,e,f in r['sc']],'资料来源：根据模型计算。各情景均设 N＝10,000 户，每户最多购买一套，销量取整。',[2.0,2.6,2.6,2.9,2.8,2.8])
    body('基准情景下，一户每年省 6.03 英镑，按 15 英镑售价约需 2.5 年回本。只将价格降至 12 英镑，月销量由 80 套升至 100 套，两种售价对应的月销售额均约 1,200 英镑。在此范围内，降价增加了交付套数，也增加了每月的配送支出。')
    heading('5.2　结论与试销安排',2)
    body('家庭原有的洗衣习惯决定了产品价值。伦敦晚间组平均每次可省 10.19 便士，中午组仅省 0.66 便士。建议中国供应商把首批样品投向白天有人在家的晚间组，试销定价以 15 英镑为中心，上下测试 12 英镑与 19 英镑。')
    body('先记录两周常规开机时间，再在相同习惯的家庭中随机分配手机提醒或磁贴，连续观察四周。用实际启动时间和程序耗电计算每户增加的节省额，试用结束后按展示价格接受订购。以真实购买率更新销量估算，并扣除制造、渠道、配送和退货成本，决定下一批的生产数量。')

    new('参考文献与数据来源')
    titles=[
        'International Energy Agency. 2022 Energy Crisis.',
        'Google. Google Search Trends on Finance and Inflation.',
        'Google. New Feature to Help People Navigate the Energy Crisis in Europe.',
        'Octopus Energy. Agile October 2024 v1: Standard Unit Rates, regions A, C and H.',
        'Office for National Statistics. Census 2021: TS054, Tenure of Household.',
        'Office for National Statistics. Regional Gross Disposable Household Income, UK: 1997 to 2023.',
        'Ofgem. Tracking Energy Consumers’ Use of Low Carbon and Flexible Products and Services: 2025.',
        'Apple App Store (UK). Octopus Energy Agile Watcher.',
        'Hildebrand. Glow Display and CAD.',
        'Agile Pricing. Free and Planner: Products and Features.',
        'Miles R. Playing with E-ink. 2023.',
        'Office for National Statistics. Population and Household Estimates, England and Wales: Census 2021.',
        'Ofgem. Energy Price Cap: Technical Approach to Market Wide Half-Hourly Settlement. 2026.'
    ]
    line('网络资料查阅日期：2026 年 12 月 29 日。',10.5)
    for i,(item,title) in enumerate(zip(sources,titles),1):
        p=doc.add_paragraph()
        p.paragraph_format.left_indent=Cm(.9)
        p.paragraph_format.first_line_indent=Cm(-.9)
        p.paragraph_format.space_after=Pt(6)
        font(p.add_run(f'[{i}]　'),11)
        link=OxmlElement('w:hyperlink')
        link.set(qn('r:id'),doc.part.relate_to(item['网址'],RT.HYPERLINK,is_external=True))
        run=p.add_run(title)
        font(run,11)
        link.append(run._r)
        p._p.append(link)
    doc.save(path)
