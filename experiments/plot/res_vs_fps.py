"""
Effective sampling frequency vs output resolution (Assessment, 7.1).
Values hardcoded from experiments/fps.py (N = 5 runs, mean ± SD).
"""
import matplotlib.pyplot as plt

RESOLUTION = ["640\u00d7360", "1280\u00d7720", "1536\u00d7864", "2304\u00d71296"]
FPS    = [(101.71, 3.70), (78.28, 7.02), (68.66, 6.12), (42.84, 4.36)]
TARGET = 120   
DESIGN = 60    

plt.rcParams.update({
    "font.family": "arial",
    "font.size": 18, "axes.spines.top": False, "axes.spines.right": False,
})

def main():
    x = range(len(RESOLUTION))
    mean = [m for m, _ in FPS]
    sd = [s for _, s in FPS]

    fig, ax = plt.subplots(figsize=(10, 5.6))
    #ax.axhline(TARGET, ls="--", lw=1, color="0.4")
    #ax.axhline(DESIGN, ls=":", lw=1.2, color="red")
   # ax.text(len(x) - 0.55, TARGET + 2, "Target (120 Hz)", ha="right", va="bottom", fontsize=9, color="0.3")
    #ax.text(len(x) - 0.55, DESIGN + 2, "Design (60 Hz)", ha="right", va="bottom", fontsize=9, color="red")

    ax.errorbar(x, mean, yerr=sd, fmt="o-", color="blue", ecolor="blue",
                lw=1.5, ms=6, elinewidth=1.2, capsize=4, capthick=1.2)
    for xi, m, s in zip(x, mean, sd):
        ax.annotate(f"{m:.1f} ± {s:.1f}", (xi, m + s), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=16)

    ax.set_xticks(list(x), RESOLUTION)
    ax.set_xlabel("Output resolution (pxs)")
    ax.set_ylabel("Effective sampling frequency (fps)")
    ax.set_ylim(0, 130)
    ax.set_xlim(-0.4, len(x) - 0.6)
    ax.grid(alpha=0.3)
    ax.set_title("Effect of Output Resolution on Sampling Frequency", fontsize=24)
    fig.tight_layout()
    fig.savefig("res_vs_fps.svg")
    fig.savefig("res_vs_fps.png", dpi=300, transparent=True)
    plt.show()

if __name__ == "__main__":
    main()