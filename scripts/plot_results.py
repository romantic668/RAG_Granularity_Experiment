"""Reproduce draft PDF figures from frozen final-run summary CSVs.

Run from any directory with Python 3 and Matplotlib. Outputs go to
latex_source/figures/ in this project tree. No remote requests are made.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
TEX_ROOT = ROOT if (ROOT / "main.tex").is_file() else ROOT / "latex_source"
OUT = TEX_ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)

def read(name):
    with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

INK, GRID = "#1d2936", "#dde5e9"
BLUE, TEAL, RUST = "#274b73", "#12766f", "#a04931"
METHODS = ["Response", "Sentence", "Atomic"]
COLS = [BLUE, TEAL, RUST]
M = read("method_metrics.csv")
PAIRS = read("paired_changes.csv")
assert [r["method"] for r in M] == [m.lower() for m in METHODS]
plt.rcParams.update({
    "font.family":"DejaVu Sans", "font.size":11, "axes.labelsize":11,
    "xtick.labelsize":11, "ytick.labelsize":11, "legend.fontsize":11,
    "text.color":INK, "axes.labelcolor":INK, "xtick.color":INK,
    "ytick.color":INK, "axes.edgecolor":"#596873",
    "pdf.fonttype":42, "savefig.facecolor":"white",
})

def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)

def axis(height=2.47):
    f,a = plt.subplots(figsize=(3.50, height), layout="constrained")
    a.spines[["top","right"]].set_visible(False)
    a.set_axisbelow(True)
    a.grid(axis="y",linewidth=.64,color=GRID)
    return f,a

def simple(name, field, label, fmt, ceiling):
    f,a=axis()
    bars=a.bar(METHODS,[float(r[field]) for r in M],color=COLS,width=.56)
    a.set_ylim(0,ceiling)
    a.set_ylabel(label)
    a.bar_label(bars,fmt=fmt,padding=3,fontsize=11)
    save(f,name)

def grouped(name, first, second, lab1, lab2, ylabel, ceiling):
    f,a=axis(2.75)
    x=range(len(METHODS))
    for k,label,c,h,offset in [(first,lab1,BLUE,"",-.17),(second,lab2,RUST,"//",.17)]:
        bars=a.bar([i+offset for i in x],[float(r[k]) for r in M],
                   width=.31,color=c,label=label,hatch=h,edgecolor="white",linewidth=.55)
        a.bar_label(bars,fmt="%.0f",padding=2,fontsize=11)
    a.set_ylim(0,ceiling)
    a.set_xticks(list(x),METHODS)
    a.set_ylabel(ylabel)
    a.legend(loc="upper center",ncols=2,frameon=False,handlelength=1.05,columnspacing=.85)
    save(f,name)

def paired():
    f,a=axis(2.85)
    names=["R to S","R to A","S to A"]
    for k,lab,c,offset,h in [("B_only_flag","New FP",RUST,-.17,"//"),
                             ("A_only_flag","Removed FP",TEAL,.17,"")]:
        vals=[int(r[k]) for r in PAIRS if r["gold_hallucinated"]=="0"]
        b=a.bar([i+offset for i in range(3)],vals,width=.30,label=lab,color=c,hatch=h,
            edgecolor="white",linewidth=.55)
        a.bar_label(b,fmt="%.0f",padding=2,fontsize=11)
    a.set_xticks(range(3),names)
    a.set_ylabel("Answers")
    a.set_ylim(0,91)
    a.legend(loc="upper center",ncols=2,frameon=False,handlelength=1.05,columnspacing=.68)
    save(f,"eval_4")

def box(ax,x,y,w,h,label,edge=BLUE,face="#f1f6fa"):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.014,rounding_size=0.018",
                               ec=edge,fc=face,lw=.95))
    ax.text(x+w/2,y+h/2,label,ha="center",va="center",fontsize=11,linespacing=1.05)

def arrow(ax,x,y,endx,endy):
    ax.annotate("",xy=(endx,endy),xytext=(x,y),
            arrowprops=dict(arrowstyle="-|>",lw=1.05,color="#536b7a",shrinkA=0,shrinkB=0))

def diagram(name, height, create):
    f,a=plt.subplots(figsize=(3.5,height))
    f.subplots_adjust(left=.02,right=.98,top=.99,bottom=.01)
    a.set(xlim=(0,1),ylim=(0,1))
    a.axis("off")
    create(a)
    save(f,name)

def system(a):
    box(a,.045,.71,.41,.18,"Fixed question\n+ passages")
    box(a,.54,.71,.41,.18,"Fixed generated\nanswer")
    box(a,.27,.39,.46,.17,"Shared verifier")
    box(a,.24,.07,.52,.16,"Answer flag +\ncharacter spans",TEAL,"#ecf6f3")
    arrow(a,.25,.695,.391,.58)
    arrow(a,.745,.695,.612,.58)
    arrow(a,.50,.375,.50,.25)

def views(a):
    box(a,.25,.75,.5,.17,"Original answer")
    for x,label in [(.026,"Whole\nanswer"),(.354,"Sentence\nspans"),(.682,"Claim\nquotes")]:
        box(a,x,.075,.291,.24,label,TEAL,"#ecf6f3")
        arrow(a,x+.145,.735 if x==.354 else .68,x+.145,.33)
    a.plot([.171,.827],[.68,.68],c="#536b7a",lw=1.05)
    a.plot([.50,.50],[.68,.735],c="#536b7a",lw=1.05)

if __name__=="__main__":
    diagram("background_1",1.74,system)
    diagram("background_2",1.46,views)
    simple("eval_1","detection_F1_pct","Detection F1 (%)","%.1f",68)
    grouped("eval_2","FP","FN","False positive","False negative","Answers",160)
    simple("eval_3","span_F1_pct","Character span F1 (%)","%.1f",41)
    paired()
    simple("eval_5","median_seconds","Median seconds / answer","%.2f",16)
    simple("eval_6","estimated_USD_300","Estimated USD / 300 answers","%.2f",4.3)
