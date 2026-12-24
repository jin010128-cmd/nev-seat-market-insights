# 分析代码与数据说明（V3.1）
数据截止 2026-12-24。个人研究项目，基于公开数据，不代表任何企业的内部信息或官方观点。
## 运行
Python 3.10+；pip install -r requirements.txt
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python model_v2.py
python scenario.py
python data_v31.py
python build_dashboard.py   # 生成 ../docs/index.html
```
- monthly_sales_v1.csv：V1 原始月度销量；new_sources.json：新增抓取证据，重复月份一致性校验；monthly_sales.csv：390条合并记录，含3条上市前明确零；未查询到的月份保持缺失。
- config_evidence.csv：38个版本证据行（不是38款车型，也非全量市场），S标配/O选装/N明确无/U未知或冲突，年款不等于发布年份。价格为指导价，不是成交价。部分版本行仅价格已核实。
- source_register.csv：行业、供应商及主要配置来源。销量URL逐行保留。
- results/backtest.csv：验证/测试逐预测点；metrics.csv、by_model.csv、by_horizon.csv、by_origin.csv；permutation.csv为GBDT+peer特征组扰动诊断，不是SHAP或因果量。
- results/reconciliation.csv：对账（2024年MINI EV只覆盖6-12月，部分未对账；海豹06为上市年4月零、5月起观测）；完整口径29组差异0。
- results/forecast.csv：2026-12至2027-02；opportunity.csv：验证集冠军、MA3、滚动同期同比、验证残差情景倍率；无全年点预测。
- results/demand.csv：车辆装配情景。S=六版本Model Y均标配、T=入门无/其他配置有、N=六版本明确无、E=历史或存在性线索不足、U=未知。E/U不估计，未知敞口单列。Model Y 与实际未来年款可能不一致。四项功能车辆不能相加。
- build_dashboard.py + dashboard_template.html：生成中英双语交互看板 ../docs/index.html（GitHub Pages）；CSV 可直接导入 Power BI / Tableau。
## 口径
盖世汽车以乘联会狭义乘用车批发为基础，可能含出口，不等同国内零售、上险、排产；10款不是市场总体。样本核心六款固定的同期同行销量特征仅由已观察历史构建，不能声称是全行业竞争指标；外部月度价格、版本销售比例、产能/定点均未获得。
## 不做的分析
不基于38个偏选配置行训练功能概率分类器，分车型划分后独立样本更少，容易过拟合。没有每月全量促销历史，无法验证价格因果效应。需求不等于订单或营收。

## V3.1 增补
- candidate_evidence_v31.csv：19款筛选清单，39条配置证据中的最新版记录；U及待核不等于无。
- scenario_inputs_v31.csv、results/stress_v31.csv：装配率与单车价值均为假设；独立量价压力测试。
- v31_data.json、source_register_v31.csv：报告与看板的数据及引用登记；旧版模型保留，不重训。
- 复算：在本目录运行 python data_v31.py。
- 版本说明：results/ 为原始运行结果；不同 scikit-learn 版本下 HistGB 测试 WAPE 可能相差约 0.7 个百分点（如 1.9 版为 25.2%），其余方法完全一致，结论不变。
