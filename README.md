# 英国动态电价下家用洗衣时段提示器的市场需求分析
全球能源危机背景下，中国供应商面向伦敦动态电价家庭的共享洗衣提示磁贴概念验证。使用英国三个电价区 23 个月的半小时报价，与固定中午、傍晚开洗分别比较。

[交互网页](https://cklp012.github.io/wash-window-study/) · [代码仓库](https://github.com/cklp012/wash-window-study)

## 文件与复现
- report/ 为六页报告及可编辑 Word 源文件。
- raw/households.csv 为 ONS/Nomis 的原始区域 CSV；observations.csv 是网页来源事实摘录；sources.csv 记录原始链接、范围、采集方式与转载口径。全部于 2026-12-29 获取。
- src/collect.py 请求 Octopus API 并自动翻页。套餐、日期和区域均已固定；半小时原始报价留在来源端。src/model.py 从每日派生数据生成滚动预测、图和情景表。src/render.py、src/report.py 与 src/layout.html 以同一模型结果生成 Word 和静态网页。
- data/daily.csv 每行是一地区一天。best_hour 是本地开洗小时；evening_p、best_p 分别为傍晚与最低成本（便士）；gap_p 和 noon_gap_p 是傍晚相比最优、傍晚相比中午的差。monthly.csv 的 conditional_units 是假定每月一万户合格触达时的条件销量。模型没有新品成交样本。
- figures/ 为可导出的趋势图。Prompt 使用记录.md 按阶段列出研究检索词、处理指令、结果与文件。

用 Python 3.11+ 在此目录执行：
```sh
python -m pip install -r requirements.txt
python src/model.py
python src/render.py
python -m http.server 8000
```
打开 http://localhost:8000 或直接打开 index.html。需要重新拉取费率时先执行 python src/collect.py。采集需要网络；已提供的日级数据足以离线复算。图表优先使用黑体，其他系统可在 src/model.py 中指定已安装的中文字体。Word 中选择“导出为 PDF”可更新打印稿。

## 估算口径
模型用截至 2026 年 11 月的电价估计 12 月每次洗衣可节省的金额。月销量按一万户目标家庭接触商品计算，取决于售价、每周调整洗衣的次数和购买意向上限。
