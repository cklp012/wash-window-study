# Prompt 使用记录
以下为本次对话中实际使用的用户指令摘录。同一任务指令覆盖多阶段；网页查询另列实际检索词。没有另行生成或代填模型问答。

|阶段|实际指令或查询|使用目的与完成工作|对应成果|
|---|---|---|---|
|换题|“尽量做得独特一点 避免和其他同学雷同的风险 换个数据来做 但是要符合学生水平”|改用分区半小时费率，将家庭行为问题转成可计算的任务时段|README.md、report/|
|数据收集|“先核查市场现状、现有产品和数据可得性，再确定最终题目。”|核对英国费率接口、既有实体显示屏和购电习惯调查|raw/sources.csv|
|竞品检索|“Octopus Agile e ink electricity price display fridge magnet washing machine Etsy price UK agile e ink display”|查到已有电子纸展示原型，收窄产品创新点|raw/sources.csv、report/|
|数据清洗|“方法应合理、可解释、能够复现”|转换英国当地时间、去重检查、验证连续半小时间隔与完整交易日|src/collect.py、data/daily.csv|
|市场分析|“对不同潜在市场进行比较，建立合理的市场筛选指标”|比较三个电价区的可节省金额与试销招募条件|data/regions.csv|
|建模|“结合历史数据开展模型验证，并设置不同市场情景”|隔离选模期与留出期，对照滚动误差，建立条件转化公式|src/model.py、data/monthly.csv、data/scenarios.csv|
|网页|“设置可调整的价格、市场渗透率或其他适用参数”|完成按月份、售价、意向上限和洗衣次数更新的试算台|index.html、src/layout.html|
|报告|“正文采用宋体小四，标题层级清晰。”|生成可编辑三线表报告并用 Word 导出 PDF|src/render.py、report/|
|核验|“网页是否可以正常访问和交互”“PDF是否控制在10页以内”|检查页数和文字提取，测试网页预设和数值变化|report/、index.html|
|网页改版|“调用ego啥的 看看别人的类似怎么设计的 然后重新修改”|用 Ego 对照 Our World in Data 的能源专题和 Agile Portal，把伦敦逐日最低成本时段做成交互日历，并重新编排试算与研究正文。|index.html、src/layout.html、src/site.js、src/site.css|
|网页再修改|“无论是标题 还是设计啥的 你能不能调用ego多看看几个网页 国内也好国外也好”|对照国家统计局、澎湃财经、英国国家统计局和 Datawrapper 的页面；改为单栏研究短文，首图并排对比两类家庭的节省额。|index.html、src/site.css、src/layout.html|
|字体与排版|“背景白底……请你看看其他网站他们的字体和标题咋排版的”|在 Ego 读取国家统计局、澎湃新闻文章的计算样式，调整标题层级、正文阅读宽度和表格底色。|src/site.css|
