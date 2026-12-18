import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"figure.dpi": 130, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})


def football_field(ranges, price, path):
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for i, (lab, a, mid, b) in enumerate(ranges):
        lo, hi = min(a, b), max(a, b)
        ax.barh(i, hi - lo, left=lo, color="#9DB4D3", height=0.5)
        ax.plot(mid, i, "k|", ms=18, mew=2)
        ax.text(hi + 4, i, f"{mid:,.0f}", va="center", fontsize=8)
    ax.axvline(price, color="#C44E52", ls="--", lw=1.2, label=f"market price Rs {price:,.0f}")
    ax.set_yticks(range(len(ranges)), [r[0] for r in ranges])
    ax.set_xlabel("Value per share (Rs)")
    ax.set_title("Valuation summary")
    ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fcff_bridge(fc, path):
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(fc))
    ax.bar(x - 0.2, fc.nopat, 0.4, label="NOPAT")
    ax.bar(x + 0.2, fc.reinvestment, 0.4, label="net reinvestment")
    ax.plot(x, fc.fcff, "k-o", ms=4, label="FCFF")
    ax.set_xticks(x, fc.index)
    ax.set_ylabel("Rs Cr")
    ax.set_title("Capex cycle: NOPAT, reinvestment and FCFF")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def sensitivity_heatmap(values, waccs, gs, price, path):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    im = ax.imshow(values, cmap="RdYlGn", aspect="auto", vmin=price * 0.3, vmax=price * 1.7)
    ax.set_xticks(range(len(gs)), [f"{g:.1%}" for g in gs])
    ax.set_yticks(range(len(waccs)), [f"{w:.1%}" for w in waccs])
    for i in range(len(waccs)):
        for j in range(len(gs)):
            ax.text(j, i, f"{values[i, j]:,.0f}", ha="center", va="center", fontsize=7)
    ax.set_xlabel("Stable growth g")
    ax.set_ylabel("WACC")
    ax.set_title("FCFF value per share (Rs)")
    ax.grid(False)
    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
