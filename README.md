# 英国动态电价下家用洗衣时段提示器的市场需求分析

大数据分析课程项目一。以伦敦为例，研究中国企业开发的共享洗衣时段提示器能给不同家庭节省多少电费，以及这些收益能支持怎样的售价。

[在线展示](https://cklp012.github.io/wash-window-study/) · [项目仓库](https://github.com/cklp012/wash-window-study) · [PDF 报告](report/洗衣时段与出海需求.pdf) · [可编辑报告](report/洗衣时段与出海需求.docx)

## 结果和口径

2025 年 1 月至 2026 年 11 月，伦敦 C 区按历史报价计算的单次可节省金额为晚间组 10.19 便士、中午组 0.66 便士。两组在滚动预测中各占一半。比较上月值、前三月均值和两者等权组合。每月只用已结束月份的信息预测下一月，按 2025 年 4–12 月平均绝对误差选定等权组合，2026 年 1–11 月逐月检验。检验期三个月均值法的 MAE 为 1.179，组合为 1.209，单位为便士/次。

2026 年 12 月的组合预测为 6.551287 便士/次。全年按同一月水平折算 52 周，计算中保留完整精度。每周调整两次、售价 £15 时，年化节省 £6.81，静态回收期 2.20 年。固定每月 10,000 户合格家庭看到商品，每户最多一套。若购买意向上限为 2%，预计月销量为 91 套。三档情景的售价、购买意向上限和使用频率均为试销假设。

潜在市场按 3,423,889 户乘以大不列颠调查中的 3%、88%、40% 估计，约 36,156 户，覆盖多种动态套餐。估计假设伦敦采用率与调查总体相当，且设备使用和错峰意向比例适用于动态电价家庭。首月渗透率取销量除以这个规模。网页下方还可按指定渗透率倒推销量。

## 文件

- [原始资料清单](raw/sources.csv) 收录 15 项来源、访问日期、采集方式、数据范围和使用说明。[人口普查](raw/households.csv) 为 Nomis 区域原表。[观测摘录](raw/observations.csv) 和 [调查指标](raw/market.csv) 区分分母。Ofgem 结算文件见第 22 页第 2.55 段，FANZ 调查见图 2.3、图 2.10 及第 38 页。
- [逐日结果](data/daily.csv) 是从 100,656 条半小时报价计算的 2,097 条区域日记录。best_hour 为当地时间，evening_p、best_p 为傍晚及最低费用，gap_p 为傍晚与最优时段之差，noon_gap_p 为傍晚与中午之差，均为便士/次。中午组节省额等于 gap_p 减 noon_gap_p。
- data/regions.csv、timing.csv 为分区和时段统计。monthly.csv 包含预热、选模、检验和预测四段，最后一行实测值留空。errors.csv 汇总 MAE 和 RMSE。scenarios.csv、sensitivity.csv、targets.csv 分别列出组合情景、单因素变化和目标渗透率对应的销量。
- src/model.py 计算结果并生成 data/model.json 与 figures/history.png。src/render.py、src/report.py 输出网页和 Word。src/layout.html、site.js、site.css 为网页模板、交互和样式。报告共 10 页，含封面和参考文献。[Prompt 使用记录](<Prompt 使用记录.md>) 按研究阶段整理。第 9 页为数据许可、获取方式和 AI 使用说明。
- [研究过程记录](研究过程记录.pdf) 保留日费用、滚动预测和销量推算实例。[文件校验清单](data/checksums.csv) 列出 13 份输入与结果文件的用途、记录数和完整 SHA-256。CSV 计数不含表头，JSON 按一个对象计。

## 复现

在项目根目录使用 Python 3.11 或以上版本执行：

```sh
python -m pip install -r requirements.txt
python src/verify.py
python src/model.py
python src/render.py
python -m http.server 8000
```

打开 http://localhost:8000 或直接打开 index.html。只更新网页可运行 python src/render.py --web-only。中文图表优先使用黑体、微软雅黑。PDF 由 Word 导出。重新生成 Word 会覆盖同名文件，填写姓名学号后请另存个人版本。

## 电价接口与数据校验

直接使用包内的逐日结果即可离线复算。重新获取电价时，在项目副本执行 python src/collect.py。接口采用公开 GET 请求，按 next 分页，每页请求量为 1,500。以下地址的末尾区域码 C 分别替换为 A、C、H。

[Octopus Energy 原始费率端点](https://api.octopus.energy/v1/products/AGILE-24-10-01/electricity-tariffs/E-1R-AGILE-24-10-01-C/standard-unit-rates/)

原采集日期 2026-12-29。UTC 查询区间为 [2025-01-01T00:00Z, 2026-12-01T00:00Z)。取含税 value_inc_vat，按 Europe/London 转换 valid_from。原始半小时序列由供应商提供，项目保存采集程序和逐日派生记录。逐日 CSV 按 LF 统一换行后的 SHA-256 为 479922229784f9a926b304553b810ae93e030614a3429f9b1a3d4aed9421759c。运行 `python src/verify.py` 会核验 13 份随附数据文件，并按日记录独立复算月均节省额、三种预测方法的 MAE 与 RMSE、回收期和销量。文件校验时仅将 CRLF 换为 LF，保留原编码和字节顺序标记。校验清单对应随附版本。若只核对逐日文件，可运行

```sh
python -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('data/daily.csv').read_bytes().replace(b'\r\n', b'\n')).hexdigest())"
```

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). 人口和收入统计来自 ONS。调查引用 Ipsos / Ofgem 的已发布统计，其余商业页面仅摘录公开事实和价格。


## 许可与引用

[Octopus Agile](https://octopus.energy/smart/agile/) 说明电价可经公开接口读取。[网站和应用条款](https://octopus.energy/policies/terms-of-use/) 保留其内容权利。项目提供按日计算结果与采集程序，原始报价由接口提供。[Ofgem 版权说明](https://www.ofgem.gov.uk/c-ofgem-2026) 所列政府版权材料按 OGL 引用，第三方内容依各自声明处理。FANZ 报告标注 © Ipsos 2025。IEA、Google 文章及商品页仅引用事实与摘要。原始资料采集日期为 2026-12-29，相关许可说明核对至 2026-12-31。
