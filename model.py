"""新能源车月度批发销量滚动预测（10款车型，2024.07–2026.11）
运行：python model.py   依赖：pandas numpy scikit-learn
规则：验证集选模，测试集只评估；每个预测起点只使用起点及之前的数据。
"""
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

P = Path(__file__).resolve().parent
O = P / "results"; O.mkdir(exist_ok=True)
raw = pd.read_csv(P / "data" / "monthly_sales.csv")
raw["month"] = pd.PeriodIndex(raw.month, freq="M")
assert not raw.duplicated(["model", "month"]).any()
full = raw.pivot(index="month", columns="model", values="sales").sort_index()
wide = full.loc["2024-07":"2026-11"]                       # 共同完整窗口：29个月 × 10款
assert wide.shape == (29, 10) and not wide.isna().any().any()
NAMES = list(wide.columns)
PEERS = ["Model 3", "Model Y", "海豚", "海鸥", "秦PLUS DM", "宋Pro DM"]  # 固定同行样本
VAL, TEST = ["2025-05", "2025-08", "2025-11"], ["2026-02", "2026-05", "2026-08"]

# ---------- 基线 ----------
def baseline(hist, n, h, m):
    a = hist[n]
    if m == "Last": return a.iloc[-1]
    if m == "MA3": return a.iloc[-3:].mean()
    if m == "Weighted MA3": return .5 * a.iloc[-1] + .3 * a.iloc[-2] + .2 * a.iloc[-3]
    if m == "Seasonal":                                     # 去年同月，缺失则用 MA3
        t = hist.index[-1] + h - 12
        v = full[n].get(t, np.nan)
        return v if pd.notna(v) and t <= hist.index[-1] else a.iloc[-3:].mean()

# ---------- 特征 ----------
def own(a):
    l = np.log1p(a)
    return [l[-1], l[-2], l[-3], l[-6], l[-3:].mean(), l[-6:].mean(), l[-6:].std(), l[-1] - l[-4]]

def feat(hist, n, h, peer):
    t = hist.index[-1] + h
    x = own(hist[n].to_numpy()) + [np.sin(2*np.pi*t.month/12), np.cos(2*np.pi*t.month/12), h]
    x += [int(n == k) for k in NAMES]
    if peer:
        others = [k for k in PEERS if k != n]
        mom = [np.log1p(hist[k].iloc[-1]) - np.log1p(hist[k].iloc[-4]) for k in others]
        lvl = [np.log1p(hist[k].iloc[-3:].mean()) for k in others]
        x += [np.mean(mom), np.mean(lvl), len(others)]
    return x

def train_set(hist, peer):
    X, y = [], []
    for i in range(5, len(hist) - 1):                       # 至少6个月历史
        for h in (1, 2, 3):
            if i + h >= len(hist): continue
            sub = hist.iloc[:i + 1]
            for n in NAMES:
                X.append(feat(sub, n, h, peer)); y.append(np.log1p(hist.iloc[i + h][n]))
    return np.array(X), np.array(y)

def ml_models():
    return {
        "Ridge": (False, make_pipeline(StandardScaler(), Ridge(alpha=10))),
        "GBDT": (False, GradientBoostingRegressor(n_estimators=80, max_depth=2, min_samples_leaf=8,
                                                   learning_rate=.05, loss="huber", random_state=42)),
        "GBDT+peer": (True, GradientBoostingRegressor(n_estimators=80, max_depth=2, min_samples_leaf=8,
                                                       learning_rate=.05, loss="huber", random_state=42)),
        "HistGB+peer": (True, HistGradientBoostingRegressor(max_iter=150, max_depth=3, min_samples_leaf=10,
                                                             learning_rate=.05, l2_regularization=1.0, random_state=42)),
    }

def predict_all(hist):
    fitted = {}
    for k, (peer, est) in ml_models().items():
        X, y = train_set(hist, peer); fitted[k] = (peer, est.fit(X, y))
    out = []
    for h in (1, 2, 3):
        for n in NAMES:
            p = {m: baseline(hist, n, h, m) for m in ["Last", "MA3", "Weighted MA3", "Seasonal"]}
            for k, (peer, est) in fitted.items():
                p[k] = max(0., float(np.expm1(est.predict([feat(hist, n, h, peer)])[0])))
            p["Blend MA3+GBDT"] = .5 * p["MA3"] + .5 * p["GBDT"]
            out += [dict(month=str(hist.index[-1] + h), horizon=h, model=n, method=m, prediction=v) for m, v in p.items()]
    return pd.DataFrame(out)

def backtest(origins, stage):
    rs = []
    for o in origins:
        d = predict_all(wide.loc[:o]); d["stage"], d["origin"] = stage, o
        d["actual"] = [wide.loc[pd.Period(m, freq="M"), n] for m, n in zip(d.month, d.model)]
        rs.append(d)
    return pd.concat(rs)

def score(d, keys):
    rows = []
    for k, g in d.groupby(keys, sort=False):
        e = g.prediction - g.actual
        rows.append(dict(zip(keys, k if isinstance(k, tuple) else (k,))) |
                    dict(n=len(g), WAPE=abs(e).sum()/g.actual.sum(), bias=e.sum()/g.actual.sum(), MAE=abs(e).mean()))
    return pd.DataFrame(rows)

if __name__ == "__main__":
    bt = pd.concat([backtest(VAL, "validation"), backtest(TEST, "test")])
    bt.to_csv(O / "backtest_predictions.csv", index=False)
    m = score(bt, ["stage", "method"]); m.to_csv(O / "metrics.csv", index=False)
    score(bt, ["stage", "method", "model"]).to_csv(O / "metrics_by_vehicle.csv", index=False)
    score(bt, ["stage", "method", "horizon"]).to_csv(O / "metrics_by_horizon.csv", index=False)
    best = m[m.stage == "validation"].sort_values("WAPE").iloc[0].method
    fc = predict_all(wide); fc.to_csv(O / "forecast.csv", index=False)
    nt = fc[fc.method.isin([best, "MA3"])].pivot_table(index="model", columns="method", values="prediction", aggfunc="sum")
    nt["差异"] = nt[best] / nt["MA3"] - 1; nt.to_csv(O / "next3_vs_ma3.csv")
    print(m.pivot(index="method", columns="stage", values="WAPE").round(4).sort_values("validation"))
    print("验证集最优：", best); print(nt.round(3)); print("三月合计", nt[[best, "MA3"]].sum().round(0).to_dict())
