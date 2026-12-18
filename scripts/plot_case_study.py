"""Regenerate the five README figures from the bundled aggregate CSVs."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/assets"
NAVY, MUTED, GRID = "#172b39", "#516774", "#e1e9eb"
TEAL, BLUE, GOLD, RUST = "#087e78", "#416da1", "#ad691e", "#a7544b"
PAPER, WHITE = "#f4f8f7", "#ffffff"
COLORS = {"bm25": BLUE, "dense": GOLD, "rrf": TEAL, "dense_rerank": "#8270a1"}
NAMES = {"bm25": "BM25", "dense": "Dense", "rrf": "RRF", "dense_rerank": "Dense + rerank"}


def read(name):
    with (ROOT / "benchmarks" / f"{name}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def canvas(title, subtitle, *, panels=1, height=4.0):
    fig, ax = plt.subplots(1, panels, figsize=(10.6, height), facecolor=PAPER)
    fig.subplots_adjust(left=.105, right=.938, bottom=.19, top=.72, wspace=.34)
    fig.text(.065, .91, title, color=NAVY, fontsize=21, fontweight="bold")
    fig.text(.065, .824, subtitle, color=MUTED, fontsize=10)
    for axis in fig.axes:
        axis.set_facecolor(WHITE)
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, colors=MUTED, labelsize=10, pad=6)
        axis.xaxis.label.set_color(MUTED)
        axis.yaxis.label.set_color(MUTED)
        axis.set_axisbelow(True)
    return fig, ax


def caption(fig, text):
    fig.text(.065, .036, text, fontsize=9, color=MUTED)


def finish(fig, name):
    fig.savefig(OUT / f"{name}.png", dpi=152, facecolor=PAPER)
    plt.close(fig)


def oracle():
    rows = read("oracle_context")
    fig, ax = canvas("The reader scores higher with annotated evidence",
                     "LoCoMo  /  Same 60 questions for each reader  /  Native answer F1", height=3.5)
    order = ["Qwen3-8B", "Qwen3-4B"]
    for y, model in enumerate(order):
        series = {r["context"]: float(r["answer_f1"]) for r in rows if r["model"] == model}
        start, end = series["retrieved"], series["oracle"]
        ax.hlines(y, start, end, linewidth=3, color="#bfd4d2")
        ax.scatter([start, end], [y, y], color=[BLUE, TEAL], s=82, zorder=3)
        ax.text(start, y+.12, f"{start:.2%}", ha="center", color=BLUE, fontweight="bold")
        ax.text(end, y+.12, f"{end:.2%}", ha="center", color=TEAL, fontweight="bold")
    ax.set_yticks([0, 1], order)
    ax.set_ylim(-.27, 1.37)
    ax.set_xlim(0, .50)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.grid(axis="x", color=GRID)
    caption(fig, "Blue: retrieved context  •  Teal: oracle context from annotated turns")
    finish(fig, "evidence-gap")


def recall():
    fig, axes = canvas("Retrieval depth changes full evidence coverage",
                       "LoCoMo  /  Multi-evidence questions only", panels=2, height=4.15)
    data = read("retrieval_sweep")
    for axis, split, n in zip(axes, ("exploration", "confirmation"), (30, 10)):
        for method in COLORS:
            rows = [r for r in data if r["split"] == split and r["group"] == "multiple" and r["retriever"] == method]
            axis.plot(range(len(rows)), [float(r["all_evidence_recall"]) for r in rows], "o-",
                      color=COLORS[method], label=NAMES[method], linewidth=2, markersize=5)
        axis.set_title(f"{split.capitalize()} · {n} questions", loc="left", color=NAVY, fontweight="bold")
        axis.set_xticks(range(5), ["4", "8", "16", "32", "64"])
        axis.set_xlabel("Top K")
        axis.set_ylim(0, .72)
        axis.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        axis.grid(axis="y", color=GRID)
    axes[0].set_ylabel("All-evidence recall")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncols=4, frameon=False, bbox_to_anchor=(.52, -.005))
    finish(fig, "retrieval-coverage")


def budget():
    rows = read("retrieval_sweep")
    fig, ax = canvas("Answer quality varies across token budgets",
                     "LoCoMo  /  RRF across five retrieval depths  /  Qwen3-4B")
    for split, color in (("exploration", TEAL), ("confirmation", GOLD)):
        points = [r for r in rows if r["split"] == split and r["group"] == "all" and r["retriever"] == "rrf"]
        x, y = [float(r["context_tokens"]) for r in points], [float(r["answer_f1"]) for r in points]
        ax.plot(x, y, "o-", color=color, linewidth=2.4, label=split.capitalize())
        for i in (0, 3, 4):
            ax.annotate(f"K={points[i]['k']}", (x[i],y[i]), xytext=(0,9 if split=="exploration" else -15),
                        textcoords="offset points", ha="center", color=color, fontsize=9)
    ax.set_xlim(0, 4050)
    ax.set_ylim(.08, .46)
    ax.set_ylabel("Native answer F1")
    ax.set_xlabel("Mean retrieved text tokens")
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.grid(axis="y", color=GRID)
    ax.legend(loc="upper left", frameon=False)
    finish(fig, "retrieval-budget")


def swaps():
    data = read("single_slot_swaps")
    result = read("swap_oracle")[0]
    fig, ax = canvas("Most fixed-budget swaps leave F1 unchanged",
                     f"LoCoMo  /  {result['replacements']} single-slot replacements  /  {result['questions']} development questions", height=3.65)
    colors = [TEAL, RUST, BLUE]
    for y, (r, color) in enumerate(zip(data, colors)):
        count = int(r["replacements"])
        ax.barh(y, count, color=color, height=.52)
        ax.text(count+8,y,str(count),va="center",color=NAVY,fontweight="bold")
    ax.invert_yaxis()
    ax.set_yticks(range(3), [r["outcome"] for r in data])
    ax.set_xlim(0, 500)
    ax.set_xlabel("Executed replacements")
    ax.grid(axis="x", color=GRID)
    caption(fig, "Reference-guided best-of-tested F1: "
            f"{float(result['original_f1']):.2%} → {float(result['best_observed_f1']):.2%}.")
    finish(fig, "swap-outcomes")


def cost():
    data = {r["mode"]:r for r in read("selection_cost")}
    fig, ax = canvas("Batching reduces reader-side selection time",
                     "LoCoMo  /  11 warm-run questions per configuration  /  Qwen3-4B", height=3.65)
    keys = ("sequential", "batched", "joint")
    elapsed = [float(data[k]["p50_seconds"]) for k in keys]
    ax.barh(range(3),elapsed,color=[BLUE,GOLD,TEAL],height=.54)
    for i, amount in enumerate(elapsed):
        ax.text(amount+.015,i,f"{amount:.3f} s",va="center",color=NAVY,fontweight="bold")
    ax.set_xlim(0, .95)
    ax.invert_yaxis()
    ax.set_yticks(range(3), ["Sequential independent", "Batched independent", "Joint selection"])
    fig.subplots_adjust(left=.22)
    ax.set_xlabel("Median warm wall time (seconds)")
    ax.grid(axis="x", color=GRID)
    caption(fig, "All three configurations retained the already-retrieved reference evidence in this sample.")
    finish(fig, "selection-latency")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for make in (oracle, recall, budget, swaps, cost):
        make()

