"""
06_make_carousel.py
Build the LinkedIn carousel: 7 portrait slides (1080x1350 px) as PNGs, plus one
PDF (LinkedIn "document" posts take a PDF).

Design rules I followed: one highlight color (ASFL orange) against gray context, thin
marks, no dual axes, direct labels only where they matter, dark "night" theme.

Usage:
    python3 06_make_carousel.py ../data ../charts
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap

# ---- theme: A Shot For Life brand colors (read from gauntlet.ashotforlife.org CSS) ----
# navy #19345E (surface), royal blue #154DA3, orange #F05522 (highlight)
ASFL_NAVY = "#19345E"
ASFL_BLUE = "#154DA3"
ASFL_ORANGE = "#F05522"
SURFACE = ASFL_NAVY
INK = "#ffffff"
INK2 = "#d6deeb"
MUTED = "#9fb0cb"
GRID = "#2a4776"
AXIS = "#3a5a8c"
BLUE = ASFL_ORANGE          # the one highlight color (kept the old name so slide code is unchanged)
GRAY = "#6a80a6"            # context marks: a muted blue-gray that sits on navy
WEDGE = "#21426f"           # midnight-6am band
SEQ = LinearSegmentedColormap.from_list("asfl_seq", ["#1c3a66", ASFL_BLUE, "#3d7fd9", "#a9cdf7"])  # one hue: ASFL blue

plt.rcParams.update({
    "font.family": ["Arial", "DejaVu Sans"], "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": AXIS,
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
})
W, H = 10.8, 13.5  # inches at 100 dpi -> 1080x1350
TOTAL = 10
PHOTOS = Path(__file__).resolve().parent.parent / "assets" / "photos"
HOUR_LABELS = ["12p", "1p", "2p", "3p", "4p", "5p", "6p", "7p", "8p", "9p", "10p", "11p",
               "12a", "1a", "2a", "3a", "4a", "5a", "6a", "7a", "8a", "9a", "10a", "11a"]


def frame(n, kicker, title, subtitle=None):
    fig = plt.figure(figsize=(W, H), dpi=100)
    fig.text(0.07, 0.94, kicker.upper(), fontsize=13, color=MUTED, weight="bold")
    fig.text(0.07, 0.905, title, fontsize=31, weight="bold", va="top", linespacing=1.15)
    if subtitle:
        fig.text(0.07, 0.79, subtitle, fontsize=16.5, color=INK2, va="top", linespacing=1.4)
    fig.text(0.07, 0.035, "Chilu Jambunathan  ·  data: WHOOP + Apple Health  ·  Python / SQL",
             fontsize=11.5, color=MUTED)
    if TOTAL:
        fig.text(0.93, 0.035, f"{n}/{TOTAL}", fontsize=11.5, color=MUTED, ha="right")
    return fig


def clean(ax):
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0, labelsize=13)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def load(d):
    hourly = pd.read_csv(d / "hourly_steps.csv", parse_dates=["hour"])
    nights = pd.read_csv(d / "nights_scored.csv", parse_dates=["night"])
    gait = pd.read_csv(d / "gauntlet_gait_2026.csv")
    reg = pd.read_csv(d / "fatigue_regression.csv").set_index("metric")
    sleeps = pd.read_csv(d / "whoop" / "sleeps.csv")
    return hourly, nights, gait, reg, sleeps


def typical_saturday(hourly, nights):
    sats = nights[(nights.weekday == "Saturday") & (~nights.is_gauntlet) &
                  (nights.night.dt.year == 2026)].night.dt.strftime("%Y-%m-%d")
    h = hourly[hourly.night.isin(sats)]
    return h.groupby("hour_from_noon").steps.mean()


def add_photo(fig, name, x, y, w, crop):
    """Place a cropped photo at (x, y) with width w (figure fractions), keeping its aspect ratio."""
    from PIL import Image, ImageOps
    img = np.asarray(ImageOps.exif_transpose(Image.open(PHOTOS / name)))  # respect phone rotation
    x0, y0, x1, y1 = crop
    img = img[y0:y1, x0:x1]
    h = w * (W / H) * (img.shape[0] / img.shape[1])
    ax = fig.add_axes([x, y, w, h])
    ax.imshow(img)
    ax.axis("off")
    return ax


def slide_cover(n):
    fig = plt.figure(figsize=(W, H), dpi=100)
    # group photo at the finish: ASFL banner (logo + Nike swoosh) and Nike jerseys, medals on
    add_photo(fig, "IMG_9274.jpg", 0, 0.48, 1.0, (0, 280, 1200, 1060))
    fig.text(0.07, 0.435, "A SHOT FOR LIFE GAUNTLET  ·  NOV 14–15, 2026  ·  MY 6TH YEAR",
             fontsize=13, color=MUTED, weight="bold")
    fig.text(0.07, 0.41, "Cancer doesn't sleep.\nFor 24 hours, neither did I.", fontsize=33,
             weight="bold", va="top", linespacing=1.15)
    stats = [("0 min", "of sleep logged, noon to noon"), ("30+ hrs", "awake before my first nap"),
             ("24 of 24", "hours with steps on my phone"), ("6 years", "of Gauntlets since 2021")]
    for i, (big, small) in enumerate(stats):
        x = 0.07 + (i % 2) * 0.46
        y = 0.255 - (i // 2) * 0.115
        fig.text(x, y, big, fontsize=36, weight="bold", color=BLUE if i == 0 else INK)
        fig.text(x, y - 0.028, small, fontsize=14.5, color=INK2)
    fig.text(0.07, 0.035, "Chilu Jambunathan  ·  data: WHOOP + Apple Health  ·  Python / SQL",
             fontsize=11.5, color=MUTED)
    if TOTAL:
        fig.text(0.93, 0.035, f"{n}/{TOTAL}", fontsize=11.5, color=MUTED, ha="right")
    return fig


def slide_clock(n, hourly, typ):
    fig = frame(n, "2026  ·  steps per hour, noon to noon",
                "My phone logged steps\nin every hour.",
                "Orange: Gauntlet night.  Gray: my other 2026 Saturdays, averaged.\nThe shaded quarter is midnight–6am.")
    g = hourly[hourly.night == "2026-11-14"].sort_values("hour_from_noon")
    ax = fig.add_axes([0.12, 0.13, 0.76, 0.56], projection="polar")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    theta = np.arange(24) * 2 * np.pi / 24
    width = 2 * np.pi / 24 * 0.78
    rmax = 1700
    ax.bar(np.pi * 1.25, rmax, width=np.pi / 2, color=WEDGE, zorder=0)  # midnight-6am wedge
    ax.bar(theta + np.pi / 24, typ.reindex(range(24)).fillna(0).values, width=width,
           color=GRAY, alpha=0.55, zorder=1)
    ax.bar(theta + np.pi / 24, g.steps.values, width=width * 0.62, color=BLUE, zorder=2)
    ax.set_ylim(0, rmax)
    ax.set_yticks([500, 1000, 1500])
    ax.set_yticklabels(["500", "1,000", "1,500 steps"], fontsize=10.5, color=MUTED)
    ax.set_rlabel_position(97)
    ax.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2])
    ax.set_xticklabels(["noon\ntip-off", "6pm", "midnight ceremony", "6am"], fontsize=14, color=INK2)
    ax.grid(color=GRID, linewidth=0.8)
    ax.spines["polar"].set_color(AXIS)
    late_avg = typ.reindex(range(12, 18)).fillna(0).sum()
    fig.text(0.07, 0.085, f"Midnight–6am: 4,829 steps.  Other 2026 Saturdays: {late_avg:,.0f} on average.",
             fontsize=17, weight="bold", color=INK)
    return fig


def slide_heatmap(n, hourly, nights, typ):
    fig = frame(n, "Six Veterans Day weekends  ·  2021–2026",
                "Six Gauntlet weekends,\nsome louder than others.",
                "Steps per hour from noon to noon. Darker = no steps.\nThe bottom row averages my other 2026 Saturdays.")
    g = nights[nights.is_gauntlet].sort_values("night")
    rows, labels = [], []
    for _, r in g.iterrows():
        h = hourly[hourly.night == r.night.strftime("%Y-%m-%d")].sort_values("hour_from_noon")
        rows.append(h.steps.values)
        labels.append(f"{r.night.year}")
    rows.append(typ.reindex(range(24)).fillna(0).values)
    labels.append("2026 Sats")
    M = np.array(rows, dtype=float)
    ax = fig.add_axes([0.17, 0.2, 0.76, 0.5])
    ax.imshow(np.clip(M, 0, 1500), cmap=SEQ, aspect="auto", vmin=0, vmax=1500)
    for x in np.arange(-0.5, 24, 1):
        ax.axvline(x, color=SURFACE, linewidth=2)
    for y in np.arange(-0.5, len(rows), 1):
        ax.axhline(y, color=SURFACE, linewidth=3)
    ax.axhline(len(rows) - 1.5, color=SURFACE, linewidth=10)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels, fontsize=15, color=INK2)
    ax.set_xticks(range(0, 24, 3))
    ax.set_xticklabels([HOUR_LABELS[i] for i in range(0, 24, 3)], fontsize=13)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.add_patch(plt.Rectangle((11.5, -0.5), 6, len(rows) - 1, fill=False, edgecolor=INK, linewidth=1.6, zorder=5))
    ax.text(14.5, -0.85, "midnight–6am", ha="center", fontsize=13, color=INK)
    # colorbar
    cax = fig.add_axes([0.17, 0.13, 0.36, 0.014])
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=SEQ, norm=plt.Normalize(0, 1500)), cax=cax, orientation="horizontal")
    cb.outline.set_visible(False)
    cb.set_ticks([0, 750, 1500])
    cb.set_ticklabels(["0", "750", "1,500+ steps/hr"])
    cax.tick_params(labelsize=11.5, length=0, colors=MUTED)
    fig.text(0.6, 0.118, "2021 and 2022 barely\nstand out", fontsize=12, color=MUTED)
    fig.text(0.07, 0.075, "Dates = weekend closest to Veterans Day (2021, 2023, 2025, 2026 sourced). One report puts 2024 a week later.",
             fontsize=11.5, color=MUTED)
    return fig


def slide_model(n, nights):
    total = len(nights)
    g = nights[nights.is_gauntlet].sort_values("anomaly_rank")
    r = {row.night.year: row.anomaly_rank for row in g.itertuples()}
    best = g.head(2)
    fig = frame(n, f"Unsupervised anomaly detection  ·  {total:,} nights, 2017–2026",
                "I never told the model\nwhich nights were Gauntlets.",
                "Isolation Forest (scikit-learn) scored every night of my phone\ndata for how unusual it was. "
                + f"It ranked {best.iloc[0].night.year} #{best.iloc[0].anomaly_rank} and {best.iloc[1].night.year} #{best.iloc[1].anomaly_rank}.")
    ax = fig.add_axes([0.07, 0.17, 0.86, 0.55])
    rng = np.random.default_rng(7)
    others = nights[~nights.is_gauntlet]
    ax.scatter(others.anomaly_score, rng.uniform(-1, 1, len(others)), s=9, color=GRAY, alpha=0.45, linewidths=0)
    gt = nights[nights.is_gauntlet].sort_values("anomaly_score")
    ys = {2021: 0.55, 2022: -0.55, 2023: 0.62, 2024: -0.5, 2025: 0.55, 2026: -0.62}
    for _, r in gt.iterrows():
        y = ys[r.night.year]
        ax.scatter(r.anomaly_score, y * 0.25, s=150, color=BLUE, edgecolors=SURFACE, linewidths=2, zorder=3)
        ax.plot([r.anomaly_score] * 2, [y * 0.25, y * 1.25], color=BLUE, linewidth=1, zorder=2)
        ax.text(r.anomaly_score, y * 1.25 + (0.08 if y > 0 else -0.08), f"{r.night.year}\n#{r.anomaly_rank:,}",
                ha="center", va="bottom" if y > 0 else "top", fontsize=13.5, color=INK, weight="bold")
    ax.set_ylim(-1.75, 1.75)
    ax.set_yticks([])
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0, labelsize=12)
    ax.set_xlabel("anomaly score  →  more unusual", fontsize=14, color=INK2, labelpad=10)
    fig.text(0.07, 0.09, "Features were built to spot overnight movement, so other late nights rank high too.\n"
             "2021 and 2022 do not stand out, and 2024 depends on a disputed date. Sorting by steps alone puts 2026 at #5.",
             fontsize=12.5, color=MUTED, linespacing=1.4)
    return fig


def slide_fatigue(n, gait, reg):
    sl = gait[gait.metric == "step_length_in"].copy()
    slope = reg.loc["step_length_in", "slope_per_hour"]
    _g = pd.read_csv(PHOTOS.parent.parent / "r" / "gait_sensitivity.csv")
    gs = _g[(_g.metric == "step_length_in") & (_g.start_hour == 0)].iloc[0]
    fig = frame(n, "2026  ·  iPhone gait data, every walk I took",
                "My stride drifted\nshorter overnight.",
                f"Over the whole event: {abs(gs.slope):.2f} in per hour shorter (95% CI {abs(gs.hi):.2f}\nto {abs(gs.lo):.2f}, grouped by walk). But 20% of my ordinary days drift\nat least this much, so I read it as consistent with\nfatigue, not proof.")
    img_w, img_h = 1125, 2000
    add_photo(fig, "late_night_court.jpg", 0.70, 0.60, 0.23, (0, 0, img_w, img_h))
    ax = fig.add_axes([0.11, 0.15, 0.82, 0.42])
    clean(ax)
    ax.axhline(29.92, color=INK2, linewidth=1.2)
    ax.text(0.3, 29.4, "my normal: 29.9 in", ha="left", va="top", fontsize=12.5, color=INK2)
    ax.scatter(sl.hours_in, sl.value, s=46, color=BLUE, edgecolors=SURFACE, linewidths=1.5, zorder=3)
    b, a = np.polyfit(sl.hours_in, sl.value, 1)
    xs = np.array([0, 24])
    ax.plot(xs, a + b * xs, color=INK, linewidth=2, zorder=4)
    ax.set_xlim(0, 24)
    ax.set_xticks(range(0, 25, 6))
    ax.set_xticklabels(["noon", "6pm", "midnight", "6am", "noon"])
    ax.set_ylabel("step length (inches)", fontsize=13)
    blocks = gait[gait.metric == "walking_speed_mph"].groupby("block").value.median()
    fig.text(0.07, 0.085, f"Walking speed: {blocks['6pm-12am']:.1f} mph at my evening peak  →  {blocks['6am-12pm']:.1f} mph by morning (normal: 2.8)",
             fontsize=13, color=MUTED)
    return fig


def slide_recovery(n, sleeps):
    s = sleeps.copy()
    nights_only = s[(s.Nap == False) & (s["Cycle start time"] < "2026-11-14")]
    typical = nights_only["REM duration (min)"].mean()
    nap = s[s["Sleep onset"].str.startswith("2026-11-15 18")]["REM duration (min)"].iloc[0]
    after = s[s["Sleep onset"].str.startswith("2026-11-16 01")]["REM duration (min)"].iloc[0]
    fig = frame(n, "WHOOP  ·  REM sleep, minutes",
                "My body bounced back.\nThat's the part that stuck with me.",
                "The next night: 2.3× my usual REM sleep (2nd-highest in 7 months)\nand a 77% recovery score, well above my 53% average.")
    ax = fig.add_axes([0.11, 0.2, 0.82, 0.45])
    clean(ax)
    labels = ["A normal night\n(Apr–Oct avg)", "First nap after\n(Sun 6pm)", "Next full night\n(Sun–Mon)"]
    vals = [typical, nap, after]
    cols = [GRAY, GRAY, BLUE]
    ax.bar(range(3), vals, width=0.5, color=cols)
    for i, v in enumerate(vals):
        ax.text(i, v + 4, f"{v:.0f} min", ha="center", fontsize=17, weight="bold", color=INK)
    ax.set_xticks(range(3))
    ax.set_xticklabels(labels, fontsize=14, color=INK2)
    ax.set_ylim(0, 210)
    ax.set_yticks([0, 50, 100, 150, 200])
    fig.text(0.07, 0.09, "I chose my 24 hours, and I got to recover.\nPatients fighting brain cancer don't get that choice.",
             fontsize=19, weight="bold", color=INK, linespacing=1.35)
    return fig


def slide_growth(n):
    fig = frame(n, "Six years in  ·  2021–2026", "I've watched this\nevent grow up.")
    fig.text(0.07, 0.775, "When I joined in 2021, it still felt like the founding stages.",
             fontsize=17, color=INK2)
    tiles = [("$275K+", "raised in 2024", "Watertown News"),
             ("$401,565", "raised in 2026  ·  1,261 participants", "ASFL")]
    for i, (big, small, src) in enumerate(tiles):
        x = 0.07 + i * 0.44
        fig.text(x, 0.66, big, fontsize=46, weight="bold", color=BLUE if i == 1 else INK)
        fig.text(x, 0.63, small, fontsize=14.5, color=INK2)
    fig.text(0.07, 0.56, "Along the way", fontsize=21, weight="bold", color=INK)
    items = ["A long-term Nike partnership",
             "Corporate sponsors this year: Jersey Mike's, Dunkin, Gatorade.\nThey made 24 hours a bit easier to get through.",
             "Friendships that started on the court and stayed with me\noff it, built around a cause bigger than any of us"]
    y = 0.515
    for it in items:
        fig.text(0.07, y, "—", fontsize=17, color=BLUE)
        fig.text(0.11, y, it, fontsize=17, color=INK2, va="top", linespacing=1.4)
        y -= 0.06 + 0.03 * it.count("\n")
    fig.text(0.07, 0.17, "Same cause. Bigger every year.", fontsize=26, weight="bold", color=INK)
    return fig


def slide_midnight(n):
    fig = frame(n, "12:00am  ·  center court", "At midnight,\nwe gathered.")
    fig.text(0.07, 0.775, "Halfway through, everyone comes together at center court\n"
             "for 20 minutes. This year's felt different.",
             fontsize=17, color=INK2, va="top", linespacing=1.45)
    items = [
        ("The slideshow", "Specific breakthroughs from this year, including\nrecent successful trials."),
        ("Behind the scenes", "A direct look at where our fundraising goes,\nand why it matters."),
        ("The partnership", "A stronger partnership between A Shot For Life\nand Mass General Brigham."),
        ("The face behind it", "I got to meet Dr. William Curry, who helps lead\nMass General's CAR-T trial, and his team."),
    ]
    y = 0.62
    for head, body in items:
        fig.text(0.07, y, head, fontsize=20, weight="bold", color=BLUE)
        fig.text(0.07, y - 0.022, body, fontsize=16, color=INK2, va="top", linespacing=1.4)
        y -= 0.115
    fig.text(0.07, 0.13, "Twelve hours in and twelve to go,\nwe got reminded what we were doing it for.",
             fontsize=21, weight="bold", color=INK, linespacing=1.35)
    return fig


def draw_bracelet(fig, rect):
    """A simple hospital-wristband graphic: band, snap, printed ID block, blank write-in line."""
    from matplotlib.patches import Circle, FancyBboxPatch
    ax = fig.add_axes(rect)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 20)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((1, 4), 98, 12, boxstyle="round,pad=0,rounding_size=6",
                                facecolor="#e9e8e3", edgecolor="none"))
    ax.add_patch(FancyBboxPatch((8, 6.2), 30, 7.6, boxstyle="round,pad=0,rounding_size=1",
                                facecolor="#ffffff", edgecolor="#c3c2b7", linewidth=1))
    ax.text(10, 11.6, "A SHOT FOR LIFE", fontsize=10.5, weight="bold", color="#0b0b0b", va="center")
    ax.text(10, 9.6, "GAUNTLET 2026", fontsize=9.5, color="#52514e", va="center")
    ax.text(10, 7.6, "ADMIT: NOV 14  12:00", fontsize=9.5, color="#52514e", va="center")
    ax.plot([44, 88], [8, 8], color="#898781", linewidth=1)
    ax.text(44, 9.2, "name / reason", fontsize=9.5, color="#898781", style="italic")
    for x in (93.5,):
        ax.add_patch(Circle((x, 10), 1.6, facecolor="#c3c2b7", edgecolor="none"))


def slide_year7(n):
    fig = frame(n, "Year 7", "Why I'll be back\nnext year.")
    add_photo(fig, "IMG_0309.jpg", 0.07, 0.585, 0.40, (180, 520, 1020, 1160))
    fig.text(0.52, 0.79, "Engraved on the back\nof the medal:", fontsize=14, color=MUTED, va="top", linespacing=1.35)
    fig.text(0.52, 0.735, "\u201cIn honor of all that\nhave passed and in\nhonor of all that are\nbattling.\u201d",
             fontsize=21, weight="bold", color=INK, va="top", linespacing=1.3)
    blocks = [
        "At check-in, every player gets a hospital bracelet, the exact kind\ncancer patients get when they're admitted.",
        "At the midnight ceremony, Sharpies went around so we could write\nthe name of someone in our lives touched by cancer, or the reason\nwe were there.",
        "I'm blessed that no one in my family has been directly affected.\nSo I play as a vessel of strength for the people around me. There\ncan never be enough awareness for cancer, and never enough\nadvocacy for cancer research.",
    ]
    y = 0.545
    for b in blocks:
        fig.text(0.07, y, b, fontsize=15, color=INK2, va="top", linespacing=1.4)
        y -= 0.032 + 0.0245 * (b.count("\n") + 1)
    fig.text(0.07, 0.165, "I'm going into year 7, and I plan to keep\nthis tradition every year.",
             fontsize=22, weight="bold", color=INK, linespacing=1.3)
    fig.text(0.07, 0.095, "It's my gratitude practice, and one of the most fulfilling things I do.",
             fontsize=15.5, color=BLUE)
    return fig


def slide_why(n):
    fig = frame(n, "Why I keep showing up", "Where the money goes")
    lines = [
        ("Glioblastoma", "The most common and most aggressive cancer that starts\nin the brain. It has almost always been fatal, even with treatment."),
        ("CAR-T at Mass General", "A Shot For Life funds immunotherapy research at Mass\nGeneral Cancer Center, including CAR-T cell therapy: it\nreprograms a patient's own immune cells to attack the tumor."),
        ("Early results", "In an early Mass General CAR-T trial, some patients' tumors\nshrank dramatically within days. Not a cure yet, and not\nalways lasting, but real progress against a brutal disease."),
    ]
    y = 0.80
    for head, body in lines:
        fig.text(0.07, y, head, fontsize=21, weight="bold", color=BLUE)
        fig.text(0.07, y - 0.022, body, fontsize=15.5, color=INK2, va="top", linespacing=1.4)
        y -= 0.165
    fig.text(0.07, 0.25, "$401,565", fontsize=60, weight="bold", color=INK)
    fig.text(0.07, 0.215, "raised by 1,261 people at the 2026 Gauntlet", fontsize=17, color=INK2)
    fig.text(0.07, 0.1, "Sources: A Shot For Life, Mass General Brigham, The Cancer Letter (Jul 2026).", fontsize=12, color=MUTED, linespacing=1.4)
    return fig


def slide_method(n, nights):
    fig = frame(n, "How I built it", "From raw exports\nto findings.")
    steps = [
        ("Python", "Streamed and parsed an 800 MB Apple Health XML export\n(iterparse) plus WHOOP CSVs."),
        ("pandas", "Cleaned it and built one row per night (3,122 nights, 2017–2026).\nCaught 2 data issues: 17% of summed steps were phone + watch duplicates,\nand WHOOP daily totals that created fake all-nighters."),
        ("scikit-learn", "Isolation Forest (unsupervised anomaly detection) to see if a\nmodel could find Gauntlet nights without labels."),
        ("Python + R", "OLS of stride on hours awake, stress-tested in R with a\nwalk-level bootstrap and ordinary-evening controls."),
        ("SQL", "PostgreSQL: CTEs, window functions and a stored procedure\nthat reruns every result under two sets of dates."),
        ("matplotlib", "This carousel, in A Shot For Life's colors."),
    ]
    y = 0.775
    for head, body in steps:
        fig.text(0.07, y, head, fontsize=19, weight="bold", color=BLUE, va="top")
        fig.text(0.30, y, body, fontsize=14.5, color=INK2, va="top", linespacing=1.4)
        y -= 0.05 + 0.024 * body.count("\n") + 0.02
    fig.text(0.07, 0.115, "Limits: steps stand in for being awake; the 2024\n"
             "date is disputed; one person's data, not a study.",
             fontsize=12.5, color=MUTED, linespacing=1.4)
    return fig


def main(data_dir, out_dir):
    global TOTAL
    d, out = Path(data_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    hourly, nights, gait, reg, sleeps = load(d)
    hourly["night"] = hourly.night.astype(str)
    typ = typical_saturday(hourly, nights)
    builders = {
        "cover": lambda n: slide_cover(n),
        "clock": lambda n: slide_clock(n, hourly, typ),
        "heatmap": lambda n: slide_heatmap(n, hourly, nights, typ),
        "model": lambda n: slide_model(n, nights),
        "fatigue": lambda n: slide_fatigue(n, gait, reg),
        "recovery": lambda n: slide_recovery(n, sleeps),
        "method": lambda n: slide_method(n, nights),
        "growth": lambda n: slide_growth(n),
        "midnight": lambda n: slide_midnight(n),
        "why": lambda n: slide_why(n),
        "year7": lambda n: slide_year7(n),
    }
    versions = {
        # data + skills first (the one to post)
        "": (out, ["cover", "clock", "heatmap", "model", "fatigue", "recovery", "method", "why"]),
        # the longer story version, kept for reference
        "_full": (out / "full", ["cover", "clock", "heatmap", "model", "fatigue", "recovery",
                                 "growth", "midnight", "why", "year7"]),
    }
    # 4 standalone images for a LinkedIn image post (no page numbers)
    versions["_post"] = (out / "post", ["cover", "clock", "model", "fatigue"])
    for suffix, (folder, order) in versions.items():
        folder.mkdir(parents=True, exist_ok=True)
        TOTAL = 0 if suffix == "_post" else len(order)
        with PdfPages(out / f"gauntlet_carousel{suffix}.pdf") as pdf:
            for i, key in enumerate(order, 1):
                f = builders[key](i)
                f.savefig(folder / (f"{i}_{key}.png" if suffix == "_post" else f"slide_{i:02d}.png"), dpi=100)
                pdf.savefig(f)
                plt.close(f)
        print(f"wrote {len(order)} slides -> gauntlet_carousel{suffix}.pdf")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
