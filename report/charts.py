import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fp="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"  # 中文字体路径，按本机修改
fm.fontManager.addfont(fp)
plt.rcParams.update({"font.family":fm.FontProperties(fname=fp).get_name(),"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#9AA5B1","axes.labelcolor":"#3A4756","xtick.color":"#3A4756","ytick.color":"#3A4756"})
T="#12607A"; O="#C0702F"; G="#B8C2CC"; L="#8FBFCF"; INK="#16263A"
from pathlib import Path
out=str(Path(__file__).resolve().parent/"img")+"/"
# 1 export vs domestic
fig,ax=plt.subplots(figsize=(7.2,3.6),dpi=200)
yrs=["2025年1–11月","2026年1–11月"]; dom=[1163.8,1010.4]; exp=[214.9,502.1]
ax.bar(yrs,dom,color=T,width=0.5,label="国内批发（批发−出口）")
ax.bar(yrs,exp,bottom=dom,color=O,width=0.5,label="出口")
for i in range(2):
    ax.text(i,dom[i]/2,f"{dom[i]:.0f}",ha="center",va="center",color="white",fontsize=12,fontweight="bold")
    ax.text(i,dom[i]+exp[i]/2,f"{exp[i]:.0f}",ha="center",va="center",color="white",fontsize=12,fontweight="bold")
    ax.text(i,dom[i]+exp[i]+25,f"合计 {dom[i]+exp[i]:.0f}",ha="center",color=INK,fontsize=11)
ax.set_ylabel("万辆"); ax.set_ylim(0,1700); ax.legend(frameon=False,loc="upper left",ncol=2)
plt.tight_layout(); plt.savefig(out+"c1_export.png"); plt.close()
# 2 price band
fig,ax=plt.subplots(figsize=(7.2,3.4),dpi=200)
b=["8万以下","8–10万","10–15万","15–20万","20万以上"]; v=[153.3,149.4,354.9,339.2,303.7]; g=["+51.8%","+78.4%","+59.5%","",""]
cols=[O,O,T,T,G]
ax.bar(b,v,color=cols,width=0.6)
for i,x in enumerate(v):
    ax.text(i,x+8,f"{x:.0f}万",ha="center",color=INK,fontsize=11)
    if g[i]: ax.text(i,x/2,g[i],ha="center",color="white",fontsize=11,fontweight="bold")
ax.set_ylabel("万辆"); ax.set_ylim(0,420)
plt.tight_layout(); plt.savefig(out+"c2_band.png"); plt.close()
# 3 threshold
fig,ax=plt.subplots(figsize=(7.2,3.8),dpi=200)
ax.axhline(10,color=G,lw=1,ls="--"); ax.text(2022.85,10.12,"10万元",color="#6B7380",fontsize=10)
lines=[("海豚 · 前排加热",[2023,2025],[12.38,10.98],T),("元UP · 加热+通风",[2025,2027],[11.98,9.48],O),("海鸥 · 前排加热",[2025,2027],[7.58,7.29],INK)]
for n,x,y,c in lines:
    ax.plot(x,y,color=c,lw=2.2,marker="o",ms=7)
    ax.text(x[0]-0.08,y[0],f"{y[0]:.2f}",ha="right",va="center",color=c,fontsize=10)
    ax.text(x[1]+0.08,y[1],f"{y[1]:.2f}",ha="left",va="center",color=c,fontsize=10)
    ax.text((x[0]+x[1])/2,(y[0]+y[1])/2+(0.75 if "元UP" in n else 0.35),n,ha="center",color=c,fontsize=10.5,fontweight="bold")
ax.scatter([2027],[7.29],s=160,facecolors="none",edgecolors=O,lw=1.6)
ax.annotate("2027款自由版：加热+通风+主驾按摩",xy=(2027,7.29),xytext=(2025.3,6.35),color=O,fontsize=10,arrowprops=dict(arrowstyle="-",color=O,lw=1))
ax.set_xlim(2022.7,2027.9); ax.set_ylim(6,13.2); ax.set_xticks([2023,2024,2025,2026,2027]); ax.set_xticklabels(["2023款","2024款","2025款","2026款","2027款"])
ax.set_ylabel("具备该功能的最低价版本（万元）")
plt.tight_layout(); plt.savefig(out+"c3_threshold.png"); plt.close()
# 4 sizing
fig,ax=plt.subplots(figsize=(7.2,3.6),dpi=200)
bands=["10万以下","10–15万","15–20万","20万以上"]; cur=[4.5,12.3,19.9,32.5]; fut=[10.3,21.7,29.8,37.4]
import numpy as np; x=np.arange(4); w=0.36
ax.bar(x-w/2,cur,w,color=G,label="当前估计（2025）")
ax.bar(x+w/2,fut,w,color=T,label="下沉情景（销量不变）")
for i in range(4):
    ax.text(x[i]-w/2,cur[i]+0.8,f"{cur[i]:.1f}",ha="center",fontsize=10,color=INK)
    ax.text(x[i]+w/2,fut[i]+0.8,f"{fut[i]:.1f}",ha="center",fontsize=10,color=INK)
    ax.text(x[i]+w/2,fut[i]+4.2,"+"+["5.8","9.5","9.9","4.9"][i],ha="center",fontsize=10,color=O,fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(bands); ax.set_ylabel("亿元"); ax.set_ylim(0,47); ax.legend(frameon=False,loc="upper left")
plt.tight_layout(); plt.savefig(out+"c4_size.png"); plt.close()
# 5 share
fig,ax=plt.subplots(figsize=(7.2,2.9),dpi=200)
n=["其他","泰极爱思","丰田纺织","安道拓","李尔","延锋"]; s=[30,5,7,12,14,32]
ax.barh(n,s,color=[G,G,G,T,T,O],height=0.6)
for i,v in enumerate(s): ax.text(v+0.6,i,f"{v}%",va="center",fontsize=10.5,color=INK)
ax.set_xlim(0,38); ax.set_xlabel("2023年中国乘用车座椅市场份额")
plt.tight_layout(); plt.savefig(out+"c5_share.png"); plt.close()
print("ok")
