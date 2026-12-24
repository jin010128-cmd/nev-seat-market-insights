# China NEV Market Intelligence

Two independent research workstreams on China's NEV market, built from public sources:

| Workstream | Dashboard | Brief |
|---|---|---|
| **Cockpit & connected services:** feature evidence matrix across six model snapshots, price ladder, service entitlement and monetization | [Open](https://jin010128-cmd.github.io/nev-seat-market-insights/cockpit/) | [`cockpit/`](cockpit/) |
| **Seating features & supplier opportunities:** configuration move-down, market sizing, price stress test, sales forecasting (below) | [Open](https://jin010128-cmd.github.io/nev-seat-market-insights/) | [`report/`](report/) |

---

## Seating Features & Supplier Opportunities

**Jin Ting** · independent research · data as of 24 Dec 2026 · public sources only, not an official company forecast

- **Interactive dashboard (English / 中文):** <https://jin010128-cmd.github.io/nev-seat-market-insights/>
- **Research report (12 pages, Chinese):** [`report/`](report/) · **Presentation:** [`report/`](report/)
- **Data and reproducible code:** [`analysis/`](analysis/)

## Research questions

1. Where is demand: domestic or export, and in which price bands?
2. How far have seat comfort features (front heating, ventilation, massage, rear heating) moved down the price ladder?
3. How large is the supplier-side market for these features, and how sensitive is it to price pressure?
4. Can monthly sales forecasts support planning, and which models need manual review?

## Key findings

| Question | Finding |
|---|---|
| Demand | Jan–Nov 2026 NEV wholesale grew by ~1.34m units while exports grew by ~2.87m; wholesale net of exports fell ~13% YoY. Cars below RMB 150k were 50.6% of 2025 domestic NEV sales. |
| Feature move-down | Same-model evidence: the cheapest BYD Yuan UP trim with heating + ventilation fell from RMB 119.8k to 94.8k; the 2027 BYD Seagull at RMB 72.9k offers ventilation and driver massage. Evidence covers a 19-model screening list (39 trim-level records; 11 models partially covered). |
| Market size | Holding 2025 volume fixed, the four features' supplier-side market moves from ~RMB 6.9bn to ~9.9bn (+43%) under an upgrade scenario; about half the uplift comes from cars below RMB 150k. |
| Price pressure | A 30.3% fall in supplier value per vehicle would offset the full upgrade uplift. |
| Forecasting | 10 models, 390 monthly observations, nine methods, time-based validation. HistGB with peer features won on validation (WAPE 29.8% vs 39.9%) but lagged the 3-month moving average on test (26.0% vs 22.5%), so it is used to flag seven models for review rather than as a point forecast. |

## Repository layout

```
├── docs/index.html          seating dashboard (GitHub Pages); docs/cockpit/ = cockpit dashboard
├── cockpit/                 cockpit & connected-services workstream (data, SQL checks, brief)
├── report/                  research report (PDF + HTML source), presentation (PPTX), chart script
└── analysis/
    ├── monthly_sales.csv            390 monthly wholesale records, source URL on every row
    ├── config_evidence.csv          trim-level configuration evidence (S standard / O optional / N none / U unknown)
    ├── candidate_evidence_v31.csv   19-model screening list with lowest verified price per feature
    ├── scenario_inputs_v31.csv      price-band volume, adoption and component-value assumptions
    ├── source_register*.csv         source register
    ├── model_v2.py                  forecasting backtest (9 methods)
    ├── scenario.py, data_v31.py     sizing, stress test and evidence tables
    ├── build_dashboard.py           builds docs/index.html from the CSV/JSON outputs
    └── results/                     all model and scenario outputs
```

## How to run

```bash
pip install -r requirements.txt
cd analysis
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python model_v2.py   # ~30 s
python scenario.py
python data_v31.py
python build_dashboard.py
```

`results/` holds the original run. Across scikit-learn versions the HistGB test WAPE can differ by about 0.7 pp (25.2% on 1.9); all other methods reproduce exactly and the conclusions do not change.

## Limitations

- "Available on some trim" is not an adoption rate; trim-level sales mix is the largest uncertainty in the sizing.
- Adoption rates and component values are stated assumptions, anchored to public industry estimates.
- Wholesale data (Gasgoo, CPCA basis) include exports; ten models are not the whole market.
- Trim prices are MSRPs, not transaction prices; model years are not launch years.

## 中文摘要

基于公开数据研究中国新能源汽车座椅舒适功能（前排加热、通风、按摩，后排加热）的配置下沉与供应商机会：拆分批发、零售与出口口径；按价格段测算 15 万元以下占 2025 年国内新能源销量 50.6%；整理 19 款筛选车型、39 条版本配置证据，跨年款显示功能门槛下探；按价格段 × 装配率 × 单车价值测算，四项功能供应商侧市场约 69 亿元，配置下沉情景约 99 亿元，单车价值下降约 30.3% 即可抵消全部增量；10 款车型 390 条月度销量回测 9 种方法，测试期 MA3 优于 HistGB，因此模型用于标记 7 款需复核车型。完整报告见 `report/`，交互看板支持中英文切换。
