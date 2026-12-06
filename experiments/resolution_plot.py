"""
Plot frame loss (%) against resolution.

Two ways to run:
  1) From recordings. Each recording is one trial, grouped by its resolution (read with ffprobe):
       python resolution_plot.py --recordings /home/uheme/bme470/scratch/resolution
  2) From a results CSV with columns: width,height,trial,expected,received,decode_errors
       python resolution_plot.py --csv resolution_results.csv
"""
import csv
import json
import os
import subprocess
from argparse import ArgumentParser
from collections import defaultdict

import numpy as np
import matplotlib.pyplot as plt

SCRATCH = "/home/uheme/bme470/scratch"
VIDEO_EXT = (".mp4", ".h264",)


def probe(path):
    """ Run ffprobe commmand
    Args:
        path: Path to a video file.
    Return:
        (width, height, decoded frame count) for the first video stream.
    """
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
         "-show_entries", "stream=width,height,nb_read_frames", "-of", "json", path],
        capture_output=True, text=True, check=True,
    ).stdout
    s = json.loads(out)["streams"][0]
    return int(s["width"]), int(s["height"]), int(s.get("nb_read_frames", 0)), int(s.get("nb_frames", 0))


def decode_errors(path):
    """Run ffmpeg error cmd
    For flags: https://github.com/transitive-bullshit/ffmpeg-cli-flags/blob/master/readme.md
    Args:
        path: Path to a video file.
    Returns:
        Number of error lines ffmpeg prints while decoding the whole file.
    """
    err = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    return len([line for line in err.splitlines() if line.strip()]) # all non empty strings


def from_recordings(folder, fps, duration):
    rows = []
    trial = defaultdict(int)
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if not name.lower().endswith(VIDEO_EXT) or not os.path.isfile(path):
            continue
        w, h, received, nb_frames = probe(path)
        trial[(w, h)] += 1
        rows.append({
            "file": name, "width": w, "height": h, "trial": trial[(w, h)],
            "expected": round(fps * duration), "nb_frames": nb_frames, "received": received,
            "decode_errors": decode_errors(path),
        })
        print(f"{name}: {w}x{h}, received {received}/{rows[-1]['expected']}, "
              f"media metadata frames {nb_frames}, "
              f"decode errors {rows[-1]['decode_errors']}")
    return rows

import pandas as pd
def write_csv(rows, path):
    rec = {
        "file": [r["file"] for r in rows],
        "width": [r["width"] for r in rows],
        "height": [r["height"] for r in rows],
        "trial": [r["trial"] for r in rows],
        "expected": [r["expected"] for r in rows],
        "nb_frames": [r["nb_frames"] for r in rows],
        "received": [r["received"] for r in rows],
        "decode_errors": [r["decode_errors"] for r in rows],
    }
    df = pd.DataFrame(rec)
    df.to_csv(path, index=False)

    print(f"Wrote {len(rows)} video stats to {path}")

    

def summarize(rows: list[dict]):
    """Group trials by resolution"""
    groups = defaultdict(list)
    errors = defaultdict(int)
    for r in rows:
        loss = (r["expected"] - r["received"]) / r["expected"] * 100
        nb_frame_loss = (r["expected"] - r.get("nb_frames", 0)) / r["expected"] * 100
        if loss < 0:
            print(f"warning: loss is negative for {r['file']}: expected {r['expected']}, received {r['received']}")
            loss = 0.0
        groups[(r["width"], r["height"])].append((loss, nb_frame_loss))
        errors[(r["width"], r["height"])] += r["decode_errors"]
    out = []

    for (w, h), losses in sorted(groups.items(), key=lambda kv: kv[0][0] * kv[0][1]):
        a = np.array(losses[0])
        b = np.array(losses[1])
        sd_a = a.std() if len(a) > 1 else 0.0
        sd_b = b.std() if len(b) > 1 else 0.0
        
        out.append((w, h, a.mean(), sd_a, len(a), b.mean(), sd_b,  len(b),errors[(w, h)]))
    return out


def plot(summary, title, out):
    mp = [w * h / 1e6 for w, h, *_ in summary] #megapxs
    mean = [m for _, _, m, *_ in summary]
    sd = [s for _, _, _, s, *_ in summary]
    mean_nb = [m for _, _, _, _, _,m, *_ in summary]
    sd_nb = [s for _, _, _, _, _, _, s, *_ in summary]

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.errorbar(mp, mean, yerr=sd, fmt="o-", capsize=4, color="black", label="Frame loss (%)")
    ax.errorbar(mp, mean_nb, yerr=sd_nb, fmt="o--", capsize=4, color="gray", label="Frame loss (metadata) (%)")
    ax.set_xlabel("Resolution (megapixels)")
    ax.set_ylabel("Frame loss (%)  mean ± SD")
    ax.set_title(title)
    ax.margins(x=0.15, y=0.15)
    ax.set_ylim(bottom=0)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=9)
    fig.tight_layout()
    fig.savefig(out, dpi=300)
    print(f"saved {out}")


if __name__ == "__main__":
    p = ArgumentParser()
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--recordings", help="Folder of encoded recordings, one file per trial")
    src.add_argument("--csv", help="Results CSV: width,height,trial,expected,received,decode_errors")
    p.add_argument("--fps", type=float, help="Configured frame rate (recordings mode)")
    p.add_argument("--duration", type=float, help="Recording duration per trial in seconds (recordings mode)")
    p.add_argument("--bitrate", default="", help="Bitrate used, for the plot title only, e.g. 5Mbps")
    p.add_argument("--out", default="resolution_vs_frame_loss.png", help="Output image path")
    args = p.parse_args()

    if args.recordings: #recordings take a while to decode.
        if args.fps is None or args.duration is None:
            print("--recordings needs --fps and --duration")
        rows = from_recordings(args.recordings, args.fps, args.duration)
        write_csv(rows, os.path.join(os.path.dirname(os.path.abspath(args.out)), "resolution_results.csv"))
    else:
        rows = pd.read_csv(args.csv).to_dict(orient="records")

    summary = summarize(rows)
    print("\nresolution   n   loss % mean ± SD   decode errors")
    for w, h, m, s, n, nb_m, nb_s, nb_n, e in summary:
        print(f"{f'{w}x{h}':<11} {n:>3}   {m:7.3f} ± {s:6.3f}   {e}")

    parts = ["H.264"] + ([args.bitrate] if args.bitrate else []) + ([f"{args.fps:g} fps"] if args.fps else [])
    plot(summary, f"Frame loss vs resolution ({', '.join(parts)})", args.out)
