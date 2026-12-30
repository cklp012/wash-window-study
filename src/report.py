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
    pf.line_spacing, pf.space_after = 1.5, Pt(4)
    for level, size in [(1,15),(2,12)]:
        st = doc.styles[f'Heading {level}']
        font(st, size, '黑体', True)
        st.paragraph_format.space_before = Pt(9)
        st.paragraph_format.space_after = Pt(5)
    section.different_first_page_header_footer = True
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

    base = r['sc'][1]
    cover = line('大数据分析课程项目一', 20, True, True, '黑体')
    cover.paragraph_format.space_before = Pt(60)
    line('全球性事件影响下的出海潜在爆款产品市场需求分析', 13, True)
    title = line('英国动态电价下家用洗衣时段提示器的市场需求分析', 18, True, True, '黑体')
    title.paragraph_format.space_before = Pt(76)
    line('——以伦敦家庭为例', 15, True)
    for i,(label,value) in enumerate([('课程名称','大数据分析'),('姓　　名','____________________'),
                                     ('学　　号','____________________'),('提交日期','2026 年 12 月 31 日')]):
        info = line(label+'　　 '+value, 14)
        info.paragraph_format.left_indent = Cm(3.9)
        info.paragraph_format.space_before = Pt(92 if i==0 else 9)

    new('摘要')
    body(f'本文以伦敦家庭为例，考察中国小家电企业向英国销售磁吸式洗衣时段提示器的可行性。根据三个供电区连续 699 天的半小时报价，逐日比较 25 个开机时点。伦敦原在 18 时开机的家庭每次平均可省 {r["evening"]:.2f} 便士，原在 12 时开机的家庭可省 {r["noon"]:.2f} 便士。按两组各占一半估算，等权组合模型预测 2026 年 12 月每次可省 {r["f"]:.2f} 便士。按该月水平年化，每周调整两次可省 {base["annual"]:.2f} 英镑，售价 15 英镑的提示器静态回收期为 {base["years"]:.2f} 年。首批试销宜选择平时傍晚洗衣、白天也有人在家的家庭。')
    line('关键词　动态电价；家庭用电；滚动预测；市场需求',10.5)
    heading('1　研究背景与目标')
    heading('1.1　能源危机与家庭用电支出',2)
    body('国际能源署指出，2021 年全球能源需求回升，欧洲天然气供应趋紧，随后俄乌冲突进一步推高能源价格[1]。2022 年，英国关于“什么时候用电便宜”的搜索增加。与能源价格有关的搜索中，询问原因、方法或时间的比例从一年前的约 10% 上升到 25%[2–3]。')
    heading('1.2　从固定低谷时段到半小时计价',2)
    body('英国传统的 Economy 7、Economy 10 套餐每天分别提供 7 或 10 小时低价电。2018 年 2 月，Octopus Energy 推出 Agile 购电套餐，电价每半小时变化一次[14]。Ofgem 在 2026 年 3 月的结算改革征求意见稿第 2.55 段说明，智能分时套餐要求用户安装智能电表并分享半小时用电数据[13]。')
    body('对轮流做家务的家庭，查价的人和开洗衣机的人可能隔着几个小时。将便宜的时间段显示在洗衣机旁，家人路过就能看见。本文比较不同家庭改变洗衣时间的收益，并据此确定提示器的目标用户、试销价格和首批订单规模。')

    new('2　目标市场和消费群体')
    heading('2.1　三个供电区的比较',2)
    body('样本包括东部（A）、伦敦（C）和南部（H）。先比较同一套餐下居民调整一次洗衣所能节省的电费，再考虑社区试销招募和跟踪的便利程度。')
    names = {'A':'东部','C':'伦敦','H':'南部'}
    rows = [[names[k], *[f'{v[x]:.2f}' for x in ('evening_p','best_p','gap_p','gain')]]
            for k,v in r['areas'].items()]
    table('表 1　三地洗衣成本与调整收益（便士/次）',['供电区','18 时开洗','最低成本','晚间组节省','两组平均节省'],rows,'资料来源：Octopus Energy[4]。按日计算后取均值，最后取两位小数。两组原在 12 时和 18 时开机。',[2.5,3.0,3.0,3.4,3.8])
    body('东部的两组平均节省额最高，伦敦最低，两地每次相差约 0.33 便士。伦敦每平方公里有 5,598 名居民，英格兰和威尔士人口最密的 20 个地方行政区均位于伦敦[12]。考虑到首轮需要在同一社区跟踪使用情况，选择伦敦 C 区，按家庭邮编核对适用费率。')
    heading('2.2　家庭规模与用电习惯',2)
    body('2021 年伦敦约有 342.39 万户家庭[5]。2023 年人口约 890 万，人均可支配收入为 35,361 英镑，高于英国平均的 24,836 英镑[6]。家庭是否愿意花十几英镑购买配件，还要看每周有几次洗衣能改时间。')
    body('2025 年 6 月，Ofgem 委托 Ipsos 调查了大不列颠 4,385 名家庭用能消费者。49% 认为分时电价能省钱，尚未使用分时电价的人中有 17% 表示未来两年可能转入[7,15]。调查报告第 38 页将全体受访者中具备洗衣错峰条件和意愿的人归为一组，占 54%。')
    body('在有洗衣机的受访者中，21% 已经只在低谷洗衣，40% 在高峰洗衣但愿意将超过四分之一的洗衣转至低谷[15]。对前一组，手机提醒和固定午间洗衣已能满足大部分需要。后一组更适合试用，尤其是家人作息不同、白天可轮流照看洗衣机的家庭。')

    new('3　数据与电费测算')
    heading('3.1　数据范围和计算方法',2)
    body('通过 Octopus Energy 接口读取 AGILE-24-10-01 套餐的含税单价[4]。2025 年 1 月至 2026 年 11 月，三个区域共 100,656 条半小时报价。时间统一换算为英国当地时间，保留负电价。各区均有 699 个完整日，每天从 08:00 至 22:00 有 28 个连续报价。')
    body('设每次洗衣耗电 0.6 度，两小时内均匀用电。每个候选时段的费用等于四段电价的均值乘以 0.6。从 08:00 起每半小时选择一个起点，最晚 20:00 开机，逐日取 25 个时段中的最低费用。用 12:00 或 18:00 开机的费用减去最低费用，即得各组每次可省的金额。')
    heading('3.2　低价时段的分布',2)
    timing = [[k,v['size'],f'{v["share_pct"]:.1f}%',f'{v["mean"]:.2f}'] for k,v in r['timing'].items()]
    table('表 2　伦敦每日最低成本洗衣时段的分布',['开机时间','天数','占比','比 18 时省（便士/次）'],timing,
          '资料来源：根据逐日报价[4]计算。多个时段费用相同时，记录最早的开机时间。',[3.7,2.6,2.6,6.8])
    body('699 天中有 538 天的最低成本起点落在 11 时至 14 时。对原在傍晚洗衣的家庭，固定改到中午已能省下约 9.53 便士，继续逐日挑选最便宜的时间只能再省 0.66 便士。后一个差额更接近提示器相对于固定午间习惯的额外价值。')
    body('工作日白天家里没人时，中午的低价时段很难利用。产品首次设置应先询问用户可以开机的时间，再从中选取连续两小时。表中结果按全天候选时段计算，试用时还需按每户实际在家时间重新比较。')

    new('4　滚动预测与样本外检验')
    heading('4.1　预测对象与选模规则',2)
    body('假设中午组与晚间组各占一半，将每日两组节省额的均值按月平均，得到 23 个月的序列。上月值法对最近的变化反应快，前三月均值法能平滑短期波动。再将两者各取一半组成第三种预测，相当于最近三个月由近及远的权重为 2/3、1/6 和 1/6。')
    body('各方法从 2025 年 4 月起逐月向前预测一步，仅使用当时已结束的月份。按 4 至 12 月的平均绝对误差（MAE）最小选模，均方根误差（RMSE）用于观察较大的偏差。2026 年 1 至 11 月用于历史样本外回测，各月更新输入，方法和权重固定。')
    error_rows = [[r['methods'][k],*[f'{x:.3f}' for x in vals.values()]] for k,vals in r['errors'].items()]
    table('表 3　单次洗衣节省额的滚动预测误差（便士/次）',['方法','选模 MAE','选模 RMSE','检验 MAE','检验 RMSE'],error_rows,'资料来源：按月度节省额计算。选模期 9 个月，检验期 11 个月。',[3.7,2.9,3.1,2.9,3.1])
    p=doc.add_paragraph()
    p.alignment=Align.CENTER
    p.add_run().add_picture('figures/history.png',width=Cm(15.4))
    line('图 1　伦敦月均单次洗衣节省额与等权组合预测',center=True,bold=True)
    line('资料来源：根据电价[4]测算。竖线分隔选模期和检验期，右端菱形为 2026 年 12 月预测值。',9)
    heading('4.2　误差来源与下一月预测',2)
    body('组合在选模期的 MAE 最低，检验期比前三月均值法高 0.03 便士。9 月节省额突升至 9.26 便士，10 月回落到 6.86，直接沿用 9 月值会高估 2.41 便士。按原定规则保留组合，12 月取 11 月值 5.80 与近三月均值 7.31 的等权平均，预测为 6.55 便士。')

    new('5　市场容量与产品定位')
    heading('5.1　潜在用户规模',2)
    body('Ofgem 调查图 2.10 中，3% 的受访者自报使用动态电价。图 2.3 显示，88% 的家庭使用洗衣机或洗烘一体机[15]。假设伦敦的动态电价采用率与大不列颠调查相同，且这类家庭的设备拥有率、愿意转移高峰洗衣的比例与调查总体相近，可估计潜在家庭数。')
    line(f'潜在家庭 ≈ {r["households"]:,} × 3% × 88% × 40% ≈ {r["pool"]:,} 户',12,True)
    body('该估计覆盖各品牌动态套餐，包含愿意调整但可能受工作时间限制的家庭。若动态套餐占比改为 2% 或 4%，其余比例固定，结果约为 2.41 万或 4.82 万户。若首批只支持 Agile，渠道还需按邮编、套餐版本及可用时段核准实际名单。')
    heading('5.2　同类工具与使用场景',2)
    table('表 4　英国市场三类替代工具',['产品','英国标价','主要功能与用户反馈'],[
        ['Agile Watcher','0.99 英镑买断','可选连续低价时段，设置手机提醒。英区 326 条评分，均分 4.5/5。'],
        ['Glow 显示器','79.99 英镑','连接智能电表，显示实时用量。商家展示的用户反馈提到连接后使用方便。'],
        ['Agile Pricing','基础版免费，订阅版 2.99 英镑/月','免费版通过邮件告知低价时段，订阅版可安排电池充放电。']
    ],'资料来源：英国应用商店及产品页面[8–10]。价格与评分取访问当日记录。',[3.4,3.6,8.7])
    body('2023 年已有爱好者把 Agile 电价曲线放到电子纸屏幕上[11]。本产品面向家人轮流洗衣的场景，屏上只显示下一次开机和结束时间。准备洗衣的人按下“已安排”，其他人就能看到这桶衣服已有安排。对于已有延时启动习惯的单人家庭，售价更低的手机应用更合适。')

    new('6　售价、回收期与销量情景')
    heading('6.1　从家庭收益到购买意向',2)
    body('以 2026 年 12 月的组合预测 g 作为单次节省额（便士），用同一水平折算全年。每周调整 w 次，年化节省 B＝52wg/100 英镑。静态回收期等于售价 P 除以 B。计算保留完整精度，表中金额与年数保留两位小数。')
    body('设一个月有 N 户符合条件的家庭看到商品，每户最多购买一套。假设能在一年内回本时，每百户中有 1 至 3 户会购买，记这个比例为 r。若年节省低于售价，购买比例按 B/P 等比例下调。三个档位用来比较试销规模。意向上限取 2% 时，若售价为 15 英镑，年节省额为 6.81 英镑，预计购买比例约为 0.91%。实际付费率可用试销订单估计。')
    line('预计月销量 Q ＝ N × r × min(1, B/P)',12,True)
    values=[[s['name'],s['price'],str(s['rate'])+'%',s['weekly'],f'{s["annual"]:.2f}',f'{s["years"]:.2f}',s['units']] for s in r['sc']]
    table('表 5　伦敦试销情景（2026 年 12 月）',['情景','售价','意向上限','次/周','年省','回收期','月销量'],values,
          '情景假设：N＝10,000 户。售价与年省单位为英镑，回收期单位为年，月销量单位为套。',[2,1.8,2.6,2.2,2.0,2.5,2.6])
    body(f'基准情景按每周两次、售价 15 英镑计算，每户年化节省 {base["annual"]:.2f} 英镑，回收期 {base["years"]:.2f} 年，预计月销 {base["units"]} 套。按未取整的购买比例计算，每一千户约有 9 户下单。渠道若只能覆盖两千户，同样条件下约售 18 套。')
    heading('6.2　市场渗透率',2)
    body('用当月购买户数除以估算的 36,156 户潜在家庭，得到首月渗透率。基准情景约为 0.252%。若将首月目标分别设为 0.10%、0.25% 和 0.50%，对应约 36、90 和 181 套。以基准购买比例推算，达到最高一档约需接触两万户，约为原定渠道规模的两倍。')

    new('7　产品优化与试销决策')
    heading('7.1　价格与使用频率的影响',2)
    rows=[]
    for i,(label,levels) in enumerate([('售价（英镑）','12、15、19'),('每周调整次数','1、2、3'),('购买意向上限','1%、2%、3%')]):
        group=r['sensitivity'][3*i:3*i+3]
        rows.append([label,levels,'、'.join(str(x['units']) for x in group)])
    table('表 6　单独改变一项条件时的预计月销量',['调整项目','依次取值','对应销量（套）'],rows,
          '资料来源：模型情景计算。除所列项目外，其余参数同表 5 基准情景。',[5,5.1,5.6])
    body('从 15 英镑降到 12 英镑，预计多售 23 套。两档月销售额都约为 1,370 英镑，低价档却要多负担 23 套生产和配送成本。若售价固定为 15 英镑，每周多调整一次洗衣，预计月销量从 91 套升至 136 套。首批样品值得优先改进在家时间设置，减少提醒了却用不上的次数。')
    heading('7.2　样品与对照试验',2)
    body('磁贴采用磁吸背板并配桌面支架。工作日和周末可分开设置在家时间，输入程序时长后，屏幕只推荐能按时完成的一段。若当天价差很小，屏幕直接显示按常用时间洗衣的费用。断网时标出上次更新日期。')
    body('建议在伦敦同一社区先记录两周开机时间，再按中午、傍晚两组分层，组内随机分配手机提醒或磁贴，连续观察四周。两组看到同样的报价和推荐时间。按当天价格比较原开机习惯与实际开机的费用，再比较两种提醒方式每户每周多省多少钱。')
    heading('7.3　市场进入建议',2)
    body('先面向多人共用洗衣机且晚间用电较多的家庭试销。按三个价格随机展示购买页面，以实际付款户数除以看到该价格的家庭数。若磁贴相对手机能增加错峰次数，且扣除制造、渠道、配送和退货费用后仍有利润，再按实付订单追加生产。')

    new('8　数据许可与获取说明')
    body('2026 年 12 月 29 日，通过 Octopus Energy 公开接口分页读取 A、C、H 三区的含税电价。采集程序按英国当地时间排列报价，将 2025 年 1 月至 2026 年 11 月的记录汇总为 2,097 条逐日数据。各项资料的访问日期列在文末。')
    table('表 7　数据范围、获取方式与许可',['文献','资料范围与获取方式','许可与引用方式'],[
        ['[1–3]','查阅国际能源署专题和 Google 文章，比较 2021—2022 年能源事件与搜索变化。','版权归原作者或发布机构，概述事件并引用公开比例。'],
        ['[4,14]','查阅 2018 年套餐推出时间。按供电区调用 Agile 费率接口，逐页读取报价。','网站与应用内容归 Octopus 所有。未见原始报价转载授权，提供采集脚本和派生数据。'],
        ['[5,6,12]','下载 Nomis 的 2021 年普查表，查阅人口密度公报及 2023 年收入表。','英国国家统计局（ONS）数据按 OGL v3.0 署名使用。'],
        ['[7,13]','查阅 2025 年调查摘要及 2026 年 3 月结算征求意见稿第 2.55 段。','Ofgem 的政府版权资料适用 OGL，第三方材料除外。'],
        ['[8–11]','记录访问日的商店标价、评分及订阅条件，查阅 2023 年电子纸原型。','版权归各权利人，摘录产品参数，概括评论要点。'],
        ['[15]','查阅 2025 年 6 月调查报告图 2.3、图 2.10 及第 38 页。','© Ipsos 2025。注明出处并引用统计值。']],
        '注：OGL 为英国开放政府许可（Open Government Licence）。各项条款与原始网址见 raw/sources.csv。',[2,7.6,6.1])
    heading('9　AI 使用与过程留痕说明')
    body('本研究使用生成式 AI 协助筛选选题、查找资料、编写采集和分析程序、制作网页及起草报告。研究方向确定后，重点核对了调查比例的分母和预测方法的选择。例如，调查中 54% 对应全体受访者，估算目标家庭时采用的是洗衣机使用者中符合高峰使用和错峰意愿条件的 40%。')
    body('《Prompt 使用记录》保留检索词和分阶段指令。《研究过程记录》列出算例及文件清单。src/collect.py 采集报价，src/model.py 从 data/daily.csv 计算预测值。运行 src/verify.py 可对照 data/checksums.csv 核验 13 份数据的 SHA-256，并复算预测误差和各情景销量。')

    new('参考文献与数据来源')
    for item in sources:
        p=doc.add_paragraph()
        p.paragraph_format.line_spacing=Pt(12)
        p.paragraph_format.space_after=Pt(4)
        p.paragraph_format.left_indent=Cm(.8)
        p.paragraph_format.first_line_indent=Cm(-.8)
        sep = chr(10) if item['编号'] in ('7','13','15') else '  '
        font(p.add_run('['+item['编号']+']  '+item['题名']+sep+'[访问日期 '+item['采集日期']+']'+'\n'),10)
        link=OxmlElement('w:hyperlink')
        link.set(qn('r:id'),doc.part.relate_to(item['网址'],RT.HYPERLINK,is_external=True))
        run=p.add_run(item['网址'])
        font(run,9)
        link.append(run._r)
        p._p.append(link)
    p=doc.add_paragraph()
    p.paragraph_format.space_before=Pt(7)
    font(p.add_run('许可及条款（2026-12-31 核对）　'),9.5,bold=True)
    for title,url in [('OGL v3.0',sources[4]['许可或版权依据']),('Ofgem 版权说明',sources[6]['许可或版权依据']),
                      ('Agile 接口说明',sources[3]['许可或版权依据'].split(' | ')[0]),('Octopus 网站条款',sources[13]['许可或版权依据'])]:
        link=OxmlElement('w:hyperlink')
        link.set(qn('r:id'),doc.part.relate_to(url,RT.HYPERLINK,is_external=True))
        run=p.add_run(title)
        font(run,9.5)
        run.underline=True
        link.append(run._r)
        p._p.append(link)
        p.add_run('　')
    doc.save(path)
