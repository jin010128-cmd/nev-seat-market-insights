"""座椅舒适功能市场空间情景测算 + 新能源批发的出口拆分
市场空间 = Σ 价格段销量 × 功能装配率 × 供应商侧单车价值（销量固定为2025年，只改变装配率）
装配率与单车价值为研究假设，锚点见报告第7页。
"""
from pathlib import Path
import pandas as pd

P = Path(__file__).resolve().parent
inp = pd.read_csv(P / "data" / "market_inputs.csv").set_index("item")["value"]

# ---------- 1. 出口拆分 ----------
w26, e26 = inp["2026年1-11月新能源批发"], inp["2026年1-11月新能源出口"]
w25 = w26 / (1 + inp["新能源批发同比"] / 100); e25 = e26 / (1 + inp["新能源出口同比"] / 100)
exp = pd.DataFrame({"2025年1-11月": [w25, e25, w25 - e25], "2026年1-11月": [w26, e26, w26 - e26]},
                   index=["新能源批发", "出口", "国内批发"])
exp["同比"] = exp["2026年1-11月"] / exp["2025年1-11月"] - 1

# ---------- 2. 价格段销量 ----------
lt10 = inp["2025年新能源销量_8万以下"] + inp["2025年新能源销量_8-10万"]
b10_15 = inp["2025年新能源销量_10-15万"]
b15_20 = inp["2025年新能源销量_10-20万合计"] - b10_15
ge20 = inp["2025年新能源乘用车国内销量"] - lt10 - b10_15 - b15_20
bands = pd.Series([lt10, b10_15, b15_20, ge20], index=["<10万", "10-15万", "15-20万", ">=20万"])

# ---------- 3. 假设 ----------
value = {"前排加热": 200, "前排通风": 500, "前排按摩": 700, "后排加热": 150}   # 元/车，供应商侧
cur = {"前排加热": [30, 55, 75, 95], "前排通风": [15, 35, 55, 85], "前排按摩": [2, 8, 20, 50], "后排加热": [0, 3, 15, 70]}
fut = {"前排加热": [55, 80, 90, 98], "前排通风": [35, 60, 75, 92], "前排按摩": [8, 20, 40, 65], "后排加热": [0, 8, 30, 80]}

def size(rate, mult=1.0):
    return pd.DataFrame({f: bands.values * 1e4 * pd.Series(r).values / 100 * value[f] * mult / 1e8
                         for f, r in rate.items()}, index=bands.index)       # 亿元

if __name__ == "__main__":
    out = P / "results"; out.mkdir(exist_ok=True)
    c, u = size(cur), size(fut)
    res = pd.DataFrame({"当前_亿元": c.sum(axis=1), "下沉情景_亿元": u.sum(axis=1)}); res["增量_亿元"] = res.diff(axis=1).iloc[:, 1]
    res.loc["合计"] = res.sum()
    feat = pd.DataFrame({"当前_亿元": c.sum(), "下沉情景_亿元": u.sum()})
    sens = pd.DataFrame({m: [size(cur, m).values.sum(), size(fut, m).values.sum()] for m in (0.75, 1.0, 1.25)},
                        index=["当前", "下沉情景"])
    exp.to_csv(out / "export_split.csv"); bands.rename("销量_万辆").to_csv(out / "price_band_volume.csv")
    res.to_csv(out / "market_size_by_band.csv"); feat.to_csv(out / "market_size_by_feature.csv"); sens.to_csv(out / "market_size_sensitivity.csv")
    print(exp.round(3)); print(bands.round(1)); print(res.round(1)); print(feat.round(1)); print(sens.round(1))
    inc = res["增量_亿元"]; print("15万以下增量占比 %.1f%%" % ((inc["<10万"] + inc["10-15万"]) / inc["合计"] * 100))
