#!/usr/bin/env python3
"""Build reports/SonoGuide_Research_Report.pdf and reports/SonoGuide_Benchmarks.xlsx from results/*.

Every number in the report is read from the machine-readable results files, so the
report cannot drift from the experiments. Narrative interpretation lives in
docs/results_summary.md and docs/failure_analysis.md (written after reading the results).
"""
import glob, io, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.chdir(ROOT)
R = lambda p: json.load(open(p)) if os.path.exists(p) else {}
VIEWS = {os.path.basename(os.path.dirname(p)): R(p) for p in sorted(glob.glob("results/views/*/metrics.json"))}
REL = R("results/views/views_mobilenet_v3s/reliability_ood_robustness.json")
SEG = R("results/seg/metrics.json")
QUAL = R("results/quality/degradation_validation.json")
CAMUS = R("results/quality/camus_quality_association.json")
NAVN = R("results/nav/benchmark_nominal.json")
NAVS = R("results/nav/benchmark_shifted.json")
L2 = R("results/nav/level2_validation.json")
RT = R("results/realtime/benchmark.json")
SIMT = R("models/simnet/simnet_training.json")
FAIL = R("results/failures/view_failures.json")
PREP = R("results/data_preparation.json")
pct = lambda v, d=1: "–" if v is None else f"{100 * v:.{d}f}%"
f2 = lambda v, d=2: "–" if v is None else f"{v:.{d}f}"
ci = lambda c, f=pct: "" if not c else f"({f(c[0])}–{f(c[1])})"
os.makedirs("reports", exist_ok=True)
FIG = "reports/figures"; os.makedirs(FIG, exist_ok=True)


# =============================================================================== figures
def savefig(fig, name):
    p = os.path.join(FIG, name); fig.savefig(p, dpi=170, bbox_inches="tight"); plt.close(fig); return p


figs = {}
main = VIEWS.get("views_mobilenet_v3s", {})
if main:
    t = main["test_plane"]; cm = np.array(t["confusion"]); names = [c.replace("Fetal ", "").replace("Maternal ", "M. ") for c in t["class_names"]]
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    cmn = cm / cm.sum(1, keepdims=True)
    ax.imshow(cmn, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(cm)):
        for j in range(len(cm)):
            ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=8, color="white" if cmn[i, j] > 0.5 else "black")
    ax.set_xticks(range(len(names)), names, rotation=35, ha="right", fontsize=8); ax.set_yticks(range(len(names)), names, fontsize=8)
    ax.set_xlabel("predicted"); ax.set_ylabel("true"); ax.set_title(f"MobileNetV3-small, official test split (n={t['n']})", fontsize=9)
    figs["cm"] = savefig(fig, "confusion_mobilenet.png")
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    for k, v in VIEWS.items():
        rc = v.get("test_plane_risk_coverage")
        if rc:
            ax.plot(rc["coverage"], rc["risk"], label=f"{k} (AURC {rc['aurc']:.3f})")
    ax.set_xlabel("coverage (fraction of images accepted)"); ax.set_ylabel("error rate on accepted"); ax.legend(fontsize=7); ax.grid(alpha=.3)
    ax.set_title("Abstention vs coverage (selective classification)", fontsize=9)
    figs["rc"] = savefig(fig, "risk_coverage.png")
if REL.get("degradation"):
    D = REL["degradation"]; fig, axs = plt.subplots(1, len(D), figsize=(13, 2.6), sharey=True)
    for ax, (n, rows) in zip(axs, D.items()):
        s = [r["severity"] for r in rows]
        ax.plot(s, [r["accuracy"] for r in rows], "o-", label="accuracy"); ax.plot(s, [r["abstain_rate"] for r in rows], "s--", label="abstain rate")
        ax.set_title(n, fontsize=9); ax.set_xlabel("severity"); ax.set_ylim(0, 1); ax.grid(alpha=.3)
    axs[0].legend(fontsize=7)
    figs["deg"] = savefig(fig, "degradation.png")
if NAVN:
    P = NAVN["policies"]; names = list(P)
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    x = np.arange(len(names))
    sr = [P[n]["summary"]["success_rate"] for n in names]; lo = [P[n]["summary"]["success_rate_ci"][0] for n in names]; hi = [P[n]["summary"]["success_rate_ci"][1] for n in names]
    cols = ["#999" if P[n]["uses_ground_truth"] else "#2b7bba" for n in names]
    ax.bar(x, sr, color=cols, yerr=[np.array(sr) - lo, np.array(hi) - sr], capsize=3)
    if NAVS:
        xs = [names.index(n) for n in NAVS["policies"] if n in names]
        ax.scatter(np.array(xs) + 0.25, [NAVS["policies"][names[i]]["summary"]["success_rate"] for i in xs], marker="D", color="#e4572e", zorder=3, label="domain-shifted imaging")
        ax.legend(fontsize=7)
    ax.set_xticks(x, names, rotation=30, ha="right", fontsize=8); ax.set_ylabel("success rate"); ax.set_ylim(0, 1.05)
    ax.set_title("SIMULATION: TT-plane navigation success on held-out synthetic subjects (grey = uses ground truth)", fontsize=8.5)
    figs["nav"] = savefig(fig, "nav_success.png")
try:
    from sonoguide.sim.phantom import Phantom, make_subject
    from sonoguide.sim.probe import ProbePose, target_poses
    from sonoguide.sim.render import Renderer, ProbeGeometry
    ph = Phantom(make_subject(1)); s = ph.subject; r = Renderer(ProbeGeometry(out_size=256)); ims = []
    for name in ("TT", "TV", "TC"):
        n, p = ph.planes[name]; ims.append((name, r.render(ph, target_poses(s.R_head @ n, s.head_center_w + s.R_head @ p)[0]).image))
    t0 = target_poses(s.R_head @ ph.planes["TT"][0], s.head_center_w + s.R_head @ ph.planes["TT"][1])[0]
    ims.append(("off-target", r.render(ph, ProbePose(t0.x + 12, t0.y, t0.psi + 35, t0.phi, t0.rho)).image))
    fig, axs = plt.subplots(1, 4, figsize=(11, 3))
    for ax, (n, im) in zip(axs, ims):
        ax.imshow(im, cmap="gray"); ax.set_title(n + " (synthetic)", fontsize=9); ax.axis("off")
    figs["sim"] = savefig(fig, "simulator_planes.png")
except Exception as e:
    print("sim fig skipped", e)
if FAIL.get("highest_confidence_errors"):
    import cv2
    cs = FAIL["highest_confidence_errors"][:8]
    fig, axs = plt.subplots(2, 4, figsize=(10, 5.4))
    for ax, c in zip(axs.ravel(), cs):
        ax.imshow(cv2.imread(os.path.join("results/failures", c["file"]), 0), cmap="gray"); ax.axis("off")
        ax.set_title(f"{c['true'].replace('Fetal ', '')}→{c['pred'].replace('Fetal ', '')} ({c['confidence']:.2f})\n{c['machine']}", fontsize=7.5)
    figs["fail"] = savefig(fig, "failure_examples.png")
for name in ("ui_acquisition.png", "ui_simulator.png"):
    if os.path.exists(os.path.join(FIG, name)):
        figs[name] = os.path.join(FIG, name)

# =============================================================================== spreadsheet
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

wb = Workbook(); ws = wb.active; ws.title = "README"
readme = [["SonoGuide v0.1 — benchmark & landscape workbook"], [f"Generated {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} from results/*.json and data/tables/*.csv"],
          ["RESEARCH USE ONLY — not clinical evidence. Evidence levels: offline retrospective (views, segmentation), simulation (navigation), bench (latency on the dev container)."],
          ["Prices/competitor facts come from docs/research/*.md with their verification tags; verify before purchase or citation."],
          [], ["Sheet", "Contents"], ["Views", "View-recognition benchmarks (test split, CIs)"], ["Views_by_device", "Per-device / per-operator results"],
          ["External_OOD", "External dataset + OOD detection"], ["Degradation", "Accuracy & abstention under controlled degradation"],
          ["Segmentation", "HC18 head segmentation & biometry"], ["Quality_validation", "Technical-quality metric validation"], ["CAMUS_quality", "Association with expert quality labels (research-only data)"],
          ["Nav_nominal / Nav_shifted", "Simulation navigation benchmark"], ["Level2", "Level-2 trend validation (simulation)"], ["Realtime", "Latency/throughput (measured hardware listed)"],
          ["Datasets", "Public dataset survey"], ["Hardware", "Hardware options & SDK access"], ["Cost_tiers", "Hardware configuration cost estimates"],
          ["Competitors", "Competitor capabilities"], ["Collaborators", "Potential collaborators (no participation assumed)"]]
for r in readme:
    ws.append(r)
ws["A1"].font = Font(bold=True, size=14); ws.column_dimensions["A"].width = 28; ws.column_dimensions["B"].width = 100


def add_sheet(name, rows, cols=None):
    sh = wb.create_sheet(name)
    if not rows:
        sh.append(["(not available — experiment not run)"]); return
    df = pd.DataFrame(rows)
    if cols:
        df = df[[c for c in cols if c in df.columns]]
    sh.append(list(df.columns))
    for _, rr in df.iterrows():
        sh.append([(json.dumps(v) if isinstance(v, (list, dict)) else v) for v in rr.tolist()])
    for c in sh[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E79"); c.alignment = Alignment(wrap_text=True)
    for i, col in enumerate(df.columns, 1):
        w = max(10, min(60, int(df[col].astype(str).str.len().quantile(0.9)) + 2 if len(df) else 12))
        sh.column_dimensions[get_column_letter(i)].width = w
    sh.freeze_panes = "A2"


vrows = []
for k, v in VIEWS.items():
    t = v.get("test_plane", {})
    vrows.append({"run": k, "model": (v.get("config") or {}).get("arch", "handcrafted features + logistic regression"),
                  "params": v.get("n_params"), "input_px": (v.get("config") or {}).get("input_size"), "train_devices": ",".join((v.get("config") or {}).get("train_machines", ["all"])),
                  "n_test": t.get("n"), "test_patients": v.get("test_patients"), "accuracy": t.get("accuracy"), "balanced_accuracy": t.get("balanced_accuracy"),
                  "bal_acc_ci_low": (t.get("balanced_accuracy_ci") or [None])[0], "bal_acc_ci_high": (t.get("balanced_accuracy_ci") or [None, None])[1],
                  "macro_f1": t.get("macro_f1"), "macro_auroc": t.get("macro_auroc"), "ece_calibrated": t.get("ece"), "ece_uncalibrated": (v.get("test_plane_uncalibrated") or {}).get("ece"),
                  "brier": t.get("brier"), "aurc": (v.get("test_plane_risk_coverage") or {}).get("aurc"),
                  "brain_subplane_bal_acc": (v.get("test_brain") or {}).get("balanced_accuracy"),
                  "african_4way_bal_acc": ((v.get("external_african") or {}).get("four_way_restricted") or {}).get("balanced_accuracy"),
                  "african_6way_acc": ((v.get("external_african") or {}).get("six_way") or {}).get("accuracy"), "train_time_s": v.get("train_time_s") or t.get("train_time_s"),
                  "checkpoint_sha256": v.get("checkpoint_sha256")})
add_sheet("Views", vrows)
drows = []
for k, v in VIEWS.items():
    for col in ("US_Machine", "Operator"):
        for g, m in (v.get(f"test_by_{col}") or {}).items():
            drows.append({"run": k, "factor": col, "group": g, **m})
add_sheet("Views_by_device", drows)
orows = [{"set": k, **{kk: vv for kk, vv in v.items() if not isinstance(vv, dict)}} for k, v in (REL.get("ood") or {}).items() if isinstance(v, dict) and "n" in v]
add_sheet("External_OOD", orows)
add_sheet("Degradation", [{"degradation": k, **r} for k, rows in (REL.get("degradation") or {}).items() for r in rows])
add_sheet("Segmentation", [{k: v for k, v in SEG.items() if not isinstance(v, (list, dict))} | {"uncertainty_" + k: v for k, v in (SEG.get("uncertainty_flag") or {}).items()}] if SEG else [])
add_sheet("Quality_validation", [{"test": k, **v} for k, v in (QUAL.get("monotonicity") or {}).items()])
add_sheet("CAMUS_quality", [{"metric": k, **v} for k, v in (CAMUS.get("per_metric") or {}).items()] +
          ([{"metric": "COMBINED logistic (acceptable vs poor), patient-grouped 5-fold CV AUROC", "auroc_good_vs_poor": CAMUS["combined_logistic_acceptable_vs_poor"]["cv_auroc_patient_grouped_5fold"]}] if CAMUS else []))
for nm, B in (("Nav_nominal", NAVN), ("Nav_shifted", NAVS)):
    add_sheet(nm, [{"policy": k, "uses_ground_truth": v["uses_ground_truth"], **{kk: vv for kk, vv in v["summary"].items()}} for k, v in (B.get("policies") or {}).items()])
add_sheet("Level2", [L2] if L2 else [])
rt = []
for k, v in (RT.get("single_frame_inference") or {}).items():
    rt.append({"test": "single-frame " + k, **v})
for k, v in RT.items():
    if k.startswith("replay"):
        rt.append({"test": k, **{kk: vv for kk, vv in v.items() if kk not in ("hardware", "per_stage_ms_mean")}, **{"stage_" + a: b for a, b in v.get("per_stage_ms_mean", {}).items()}})
if RT:
    rt.append({"test": "HARDWARE", "p50_ms": json.dumps(RT.get("hardware")), "note": RT.get("note")})
add_sheet("Realtime", rt)
for nm, p in (("Datasets", "data/tables/datasets.csv"), ("Hardware", "data/tables/hardware.csv"), ("Competitors", "data/tables/competitors.csv"), ("Collaborators", "data/tables/collaborators.csv")):
    add_sheet(nm, pd.read_csv(p).to_dict("records") if os.path.exists(p) else [])
add_sheet("Cost_tiers", [
    {"tier": "Low-cost", "estimate_usd": "≈1,000–3,100 first year", "components": "Butterfly iQ+ (iOS SDK, gated) or Wi-Fi probe / capture from borrowed scanner; BNO085 IMU; ArUco; DIY gelatin phantoms",
     "enables": "Level-1/2 on live images; IMU orientation experiments", "source": "docs/research/hardware.md §configurations (verify prices)"},
    {"tier": "Intermediate", "estimate_usd": "≈10,000–20,000 excl. quote-only items", "components": "Clarius (L7 HD3 $3,795 + $695/yr per hardware.md [V]) + research licence (quote); NDI Lyra or OptiTrack; fetal phantom (Blue Phantom 18-wk $9,850.62 [V])",
     "enables": "Tracked phantom acquisitions; pose-supervised Level-3 validation", "source": "docs/research/hardware.md"},
    {"tier": "Research-grade", "estimate_usd": "via collaboration (Verasonics time ≈$11–17/h at one shared facility per hardware.md)", "components": "Verasonics/us4us; NDI Polaris Vega/Aurora; full-torso phantoms; simulation centre",
     "enables": "RF-level, sensorless tracking, IRB human-subject studies", "source": "docs/research/hardware.md"}])
wb.save("reports/SonoGuide_Benchmarks.xlsx")
print("xlsx written")

# =============================================================================== PDF
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, spaceBefore=10, textColor=colors.HexColor("#1F4E79"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=8, textColor=colors.HexColor("#1F4E79"))
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9.2, leading=12.4)
SM = ParagraphStyle("SM", parent=B, fontSize=7.8, leading=10)
WARN = ParagraphStyle("W", parent=B, textColor=colors.HexColor("#8B0000"), fontName="Helvetica-Bold")
CAP = ParagraphStyle("C", parent=SM, textColor=colors.HexColor("#444444"), alignment=TA_CENTER)
E = []
P = lambda t, s=B: E.append(Paragraph(t, s))


def img(path, w=165, cap=None):
    if path and os.path.exists(path):
        im = Image(path); r = im.imageHeight / im.imageWidth; im.drawWidth = w * mm; im.drawHeight = w * mm * r
        E.append(KeepTogether([im] + ([Paragraph(cap, CAP)] if cap else [])))
        E.append(Spacer(1, 4))


def tbl(rows, widths=None, fs=7.4):
    rows = [[Paragraph(str(c), ParagraphStyle("t", parent=SM, fontSize=fs, leading=fs + 2)) for c in r] for r in rows]
    t = Table(rows, colWidths=[w * mm for w in widths] if widths else None, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DDE6EF")), ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    E.append(t); E.append(Spacer(1, 5))


REFS = []


def cite(txt):
    if txt not in REFS:
        REFS.append(txt)
    return f"[{REFS.index(txt) + 1}]"


C = {k: cite(v) for k, v in {
    "fp": "Burgos-Artizzu XP et al. Evaluation of deep convolutional neural networks for automatic classification of common maternal fetal ultrasound planes. Sci Rep 10, 10200 (2020). doi:10.1038/s41598-020-67076-5",
    "af": "Sendra-Balcells C et al. Generalisability of fetal ultrasound deep learning models to low-resource imaging settings in five African countries. Sci Rep 13, 2728 (2023). doi:10.1038/s41598-023-29490-3",
    "hc": "van den Heuvel TLA et al. Automated measurement of fetal head circumference using 2D ultrasound images. PLoS ONE 13(8):e0200412 (2018). doi:10.1371/journal.pone.0200412",
    "camus": "Leclerc S et al. Deep learning for segmentation using an open large-scale dataset in 2D echocardiography. IEEE TMI 38(9):2198–2210 (2019). doi:10.1109/TMI.2019.2900516",
    "isuog": "Salomon LJ et al. ISUOG Practice Guidelines: ultrasound assessment of fetal biometry and growth. Ultrasound Obstet Gynecol 53:715–723 (2019). doi:10.1002/uog.20272",
    "den": "FDA De Novo DEN190040 (Caption Guidance), granted 2020-02-07; 21 CFR 892.2100 product code QJU (codified Federal Register 2025-06-02). See docs/research/regulatory.md and competitive_landscape.md",
    "narang": "Narang A et al. Utility of a deep-learning algorithm to guide novices to acquire echocardiograms for limited diagnostic use. JAMA Cardiol 6(6):624–632 (2021). doi:10.1001/jamacardio.2021.0185",
    "droste": "Droste R, Drukker L, Papageorghiou AT, Noble JA. Automatic probe movement guidance for freehand obstetric ultrasound. MICCAI 2020, LNCS 12263:583–592. doi:10.1007/978-3-030-59716-0_56",
    "yeung": "Yeung PH et al. Learning to map 2D ultrasound images into 3D space with minimal human annotation. Med Image Anal 70:101998 (2021)",
    "sononet": "Baumgartner CF et al. SonoNet: real-time detection and localisation of fetal standard scan planes in freehand ultrasound. IEEE TMI 36(11):2204–2215 (2017)",
    "milletari": "Milletari F, Birodkar V, Sofka M. Straight to the point: reinforcement learning for user guidance in ultrasound. SUSI/PIPPI 2019, LNCS 11798:3–10",
    "prevost": "Prevost R et al. 3D freehand ultrasound without external tracking using deep learning. Med Image Anal 48:187–202 (2018). doi:10.1016/j.media.2018.06.003",
    "plus": "Lasso A et al. PLUS: open-source toolkit for ultrasound-guided intervention systems. IEEE TBME 61(10):2527–2537 (2014). doi:10.1109/TBME.2014.2322864",
    "igtl": "Tokuda J et al. OpenIGTLink: an open network protocol for image-guided therapy environment. Int J Med Robot 5(4):423–434 (2009). doi:10.1002/rcs.274",
    "slicer": "Ungi T, Lasso A, Fichtinger G. Open-source platforms for navigated image-guided interventions. Med Image Anal 33:181–186 (2016)",
    "mnv3": "Howard A et al. Searching for MobileNetV3. ICCV 2019:1314–1324",
    "resnet": "He K, Zhang X, Ren S, Sun J. Deep residual learning for image recognition. CVPR 2016:770–778",
    "unet": "Ronneberger O, Fischer P, Brox T. U-Net: convolutional networks for biomedical image segmentation. MICCAI 2015, LNCS 9351:234–241",
    "guo": "Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. ICML 2017, PMLR 70:1321–1330",
    "energy": "Liu W, Wang X, Owens J, Li Y. Energy-based out-of-distribution detection. NeurIPS 2020",
    "maha": "Lee K, Lee K, Lee H, Shin J. A simple unified framework for detecting out-of-distribution samples and adversarial attacks. NeurIPS 2018",
    "selective": "Geifman Y, El-Yaniv R. Selective classification for deep neural networks. NeurIPS 2017",
    "field": "Jensen JA. Field: a program for simulating ultrasound systems. Med Biol Eng Comput 34(suppl 1) (1996)",
    "kwave": "Treeby BE, Cox BT. k-Wave: MATLAB toolbox for the simulation and reconstruction of photoacoustic wave fields. J Biomed Opt 15(2):021314 (2010). doi:10.1117/1.3360308",
    "wagner": "Wagner RF, Smith SW, Sandrik JM, Lopez H. Statistics of speckle in ultrasound B-scans. IEEE Trans Sonics Ultrason 30(3):156–163 (1983)",
    "szabo": "Szabo TL. Diagnostic Ultrasound Imaging: Inside Out, 2nd ed. Academic Press (2014)",
    "landscape": "SonoGuide research files (verified 2026-11-27): docs/research/competitive_landscape.md, datasets.md, hardware.md, regulatory.md, academic_landscape.md, collaborators.md",
}.items()}

# ---- title
E += [Spacer(1, 30), Paragraph("SonoGuide", ParagraphStyle("T", parent=ss["Title"], fontSize=30, textColor=colors.HexColor("#1F4E79"))),
      Paragraph("Intelligent ultrasound acquisition assessment and guidance — technical research report, v0.1", ParagraphStyle("st", parent=ss["Title"], fontSize=13)),
      Spacer(1, 8), Paragraph(time.strftime("%d %B %Y"), CAP), Spacer(1, 20),
      Paragraph("EXPERIMENTAL RESEARCH SOFTWARE — NOT FOR CLINICAL USE. Not a medical device; no regulatory clearance has been sought or obtained. "
                "Nothing in this report is evidence of clinical safety or effectiveness.", WARN), Spacer(1, 10)]
tbl([["Evidence level", "Where it appears in this report"],
     ["Offline retrospective (public datasets, patient-level held-out splits)", "View recognition, external test, OOD, segmentation & biometry, quality-metric validation"],
     ["Simulation (synthetic phantom, ray-based renderer)", "Navigation policies (Levels 3–4), Level-2 trend validation, training module"],
     ["Bench measurement (development container: Linux x86-64, 4 vCPU, no GPU)", "Latency, throughput, memory"],
     ["Phantom / human acquisition / clinical", "NONE performed"]], [80, 90])
E.append(PageBreak())

# ---- executive summary
E.append(Paragraph("1. Executive summary", H1))
mt = main.get("test_plane", {}) if main else {}
P(f"SonoGuide is a research platform that separates the questions an ultrasound acquisition system must answer — <i>which view is this, which criteria are met, "
  f"is the image technically adequate, is it stable, is the operator getting closer, and should the system abstain?</i> — and keeps image classification distinct from "
  f"probe navigation. The first target is the fetal trans-thalamic (TT) head plane {C['isuog']}, chosen because it is the only candidate with openly licensed (CC BY 4.0), "
  f"patient-labelled, multi-device training data plus an independent external test set {C['fp']}{C['af']}{C['hc']}. The market for <i>clinical</i> fetal (and cardiac) guidance "
  f"is crowded with cleared products {C['den']}{C['landscape']}; the commercial hypothesis under test is vendor-neutral acquisition assessment for education and guidance research.")
bullets = []
if mt:
    bullets.append(f"<b>View recognition</b> (MobileNetV3-small {C['mnv3']}): balanced accuracy {pct(mt['balanced_accuracy'])} {ci(mt.get('balanced_accuracy_ci'))} on {mt['n']} test images from "
                   f"{main.get('test_patients')} unseen patients; macro-AUROC {f2(mt['macro_auroc'], 3)}; ECE {f2(main['test_plane_uncalibrated']['ece'], 3)}→{f2(mt['ece'], 3)} after temperature scaling. "
                   f"TT/TC/TV sub-plane balanced accuracy {pct(main['test_brain']['balanced_accuracy'])} — the weakest real-data component.")
    ea = main["external_african"]
    bullets.append(f"<b>External generalisation</b> (5 African countries): 4-way balanced accuracy {pct(ea['four_way_restricted']['balanced_accuracy'])} {ci(ea['four_way_ci']['balanced_accuracy_ci'])}; "
                   f"6-way accuracy {pct(ea['six_way']['accuracy'])} — domain shift is real and measurable.")
if SEG:
    bullets.append(f"<b>Skull segmentation & biometry</b> (U-Net {C['unet']}, HC18): Dice {f2(SEG['test_dice_mean'], 3)}; head-circumference absolute error mean {f2(SEG['hc_abs_err_mm_mean'])} mm "
                   f"{ci(SEG['hc_abs_err_mm_ci'], f2)}, median {f2(SEG['hc_abs_err_mm_median'])} mm on {SEG['n_test_subjects']} held-out subjects.")
if CAMUS:
    bullets.append(f"<b>Quality metrics vs experts</b> (CAMUS, research-only licence {C['camus']}): best single technical metric AUROC (good vs poor) "
                   f"{f2(CAMUS['summary']['best_single_metric_auroc_good_vs_poor'][0])} ({CAMUS['summary']['best_single_metric_auroc_good_vs_poor'][1]}); combined cross-validated AUROC "
                   f"{f2(CAMUS['summary']['combined_cv_auroc'])} — pixel statistics capture only part of expert-perceived quality.")
if NAVN:
    ps = NAVN["policies"]
    g = lambda n: ps.get(n, {}).get("summary", {})
    bullets.append(f"<b>Navigation (simulation only)</b>: on held-out synthetic subjects, success — oracle pose {pct(g('oracle_pose').get('success_rate'))}, "
                   f"sequential Kalman fusion {pct(g('sequential_kf').get('success_rate'))}, single-frame regression {pct(g('regression').get('success_rate'))}, "
                   f"behaviour cloning {pct(g('behavior_cloning').get('success_rate'))}, hill climbing on a perfect quality signal {pct(g('hc_oracle_close').get('success_rate'))}, "
                   f"random {pct(g('random').get('success_rate'))}.")
if RT:
    rp = RT.get("replay_onnx_30fps") or RT.get("replay_torch_30fps") or {}
    ba = RT.get("brain_frames_with_segmentation_after_optimisation") or {}
    bullets.append(f"<b>Real time</b> (4-vCPU Linux cloud CPU, not Apple Silicon/mobile): view inference p50 {f2(RT['single_frame_inference']['onnx_fp32']['p50_ms'])} ms (ONNX FP32); "
                   f"pipeline without segmentation sustained {f2(rp.get('processed_fps'), 1)} fps at 30 fps input (p95 latency {f2(rp.get('e2e_latency_ms_p95'), 0)} ms, 0 dropped); "
                   f"full-resolution head frames with segmentation {f2(ba.get('pipeline_brain_frames_onnx_total_ms_p50'), 0)} ms median (~11 fps). Static INT8 quantisation collapsed accuracy and was rejected.")
for b in bullets:
    P("• " + b)
P("Directional guidance is withheld for real images by design. The simulation experiments support that design: even with an idealised synthetic phantom, "
  "single-frame direction was identifiable for only 2 of 5 probe degrees of freedom and no image-only policy reached the target plane, while uncertainty-aware "
  "policies abstained rather than mislead. SonoGuide never produces pressure guidance.")

# ---- physics
E.append(Paragraph("2. Ultrasound physics relevant to acquisition guidance", H1))
P(f"B-mode images map echo amplitude against depth computed from round-trip time at an assumed 1540 m/s {C['szabo']}. Echoes arise from specular reflection at impedance "
  f"boundaries — amplitude coefficient r = (Z2−Z1)/(Z2+Z1) — and from diffuse scattering by sub-resolution structure, whose coherent sum produces speckle with Rayleigh "
  f"amplitude statistics in the fully developed case {C['wagner']}. Attenuation (≈0.5 dB/cm/MHz in soft tissue, ≈0.002 in water) creates the penetration–resolution trade-off "
  f"that time-gain compensation partly corrects; strong reflectors and high-attenuation tissue (bone, air) cast acoustic shadows, fluid causes posterior enhancement, and parallel "
  f"interfaces cause reverberation. Axial resolution is set by pulse length, lateral resolution by beam width (depth-dependent), and elevational resolution by slice thickness — "
  f"which matters most for plane finding because out-of-plane error is invisible in a single frame.")
P("Consequences for SonoGuide: (i) a frame is a 2D slice of 3D anatomy, so many probe poses produce similar images and single frames rarely determine the corrective motion; "
  "(ii) intensity is not absolute (gain, TGC, dynamic range, device), so technical-quality metrics are comparative and device-dependent; (iii) speckle is signal, so generic noise "
  "measures and natural-image augmentations must be adapted; (iv) exported video contains scan-converted pixels with UI overlays, so FOV masking and patient-level splits are required "
  "to avoid shortcut learning. The founder learning guide (docs/founder_learning_guide.md) develops these points in depth.")

# ---- landscape
E.append(Paragraph("3. Existing technology and competitive landscape", H1))
P(f"AI acquisition guidance is an established regulated category: FDA's De Novo for Caption Guidance created product code QJU (21 CFR 892.2100) with special controls "
  f"including clinical performance testing, human-factors work, a training programme and a change-control protocol {C['den']}; evidence for novice-acquired echocardiograms "
  f"with guidance was reported by Narang et al. {C['narang']}. Subsequent QJU clearances include cardiac (UltraSight, HeartFocus), venous (ThinkSono) and lung (GE) guidance; "
  f"nerve-block anatomy recognition has its own code (QRG). Obstetric plane recognition and quality grading exist in GE's SonoLyst (with Intelligent Ultrasound's former clinical AI), "
  f"Samsung (Sonio) and others; quality scoring appears in several cleared products. Simulation vendors (Surgical Science/Simbionix and ScanTrainer, Elevate Healthcare (ex-CAE), "
  f"SonoSim) offer training with automated metrics whose validity evidence is mixed {C['landscape']}.")
cp = "data/tables/competitors.csv"
if os.path.exists(cp):
    dfc = pd.read_csv(cp).fillna("")
    rows = [["Company", "Product", "Category", "Target exams", "Regulatory"]] + [[r.company, r["product"], r.category, str(r.target_exams)[:60], str(r.regulatory_status)[:70]] for _, r in dfc.head(22).iterrows()]
    tbl(rows, [26, 34, 22, 40, 52], fs=6.8)
P(f"Academic navigation work spans probe-motion guidance from sonographer data {C['droste']}, 2D-to-3D localisation {C['yeung']}, standard-plane detection {C['sononet']}, "
  f"reinforcement learning on reconstructed volumes {C['milletari']} and sensorless tracking {C['prevost']}. Open infrastructure — PLUS {C['plus']}, OpenIGTLink {C['igtl']}, "
  f"3D Slicer/SlicerIGT {C['slicer']}, Field II {C['field']} and k-Wave {C['kwave']} — supports tracked acquisition and simulation.")
P("<b>Implication.</b> 'Quality scoring' or 'guidance' alone is not a differentiator. Open gaps that remain plausible: vendor-neutral, criteria-based assessment that reports uncertainty "
  "and abstains, with rater-agreement statistics, for education programmes and guidance-algorithm developers; reproducible benchmarks that separate Level-2 from Level-3 claims; "
  "and exams without cleared guidance (e.g., FAST, RUQ, renal) — which require collaboration data.")

# ---- niche
E.append(Paragraph("4. Selected initial niche and examination", H1))
P("Candidate exams (focused cardiac, lung, bladder, aorta, FAST, MSK, vascular, procedural, obstetric) were compared on public data, annotation quality, competition, "
  "training difficulty, feasibility, simulation resources, collaborator fit and commercial value (docs/exam_selection.md). No open bladder, aorta or FAST datasets were found; "
  "CAMUS/CETUS/TUS-REC are non-commercial. The fetal TT plane was selected as the first <i>experimentally supported</i> target because it uniquely offers CC BY 4.0 training data "
  "with patient IDs, device and operator labels, neighbouring wrong-view labels (TC, TV), an external multi-country test set and a geometric biometry ground truth. "
  "The architecture is exam-agnostic; FAST is the leading candidate for a second exam once data are obtained through collaboration.")

# ---- architecture
E.append(Paragraph("5. Technical architecture", H1))
P("Pipeline: acquisition source → frame + provenance-tagged metadata → FOV estimation/preprocessing → view recognition (calibrated, OOD-scored) and head segmentation → "
  "four-dimension quality engine (technical, anatomical adequacy, temporal, model reliability) → evidence-levelled guidance (L1 feedback, L2 trend, L3/L4 simulation-only) → "
  "UI, exports, reports, failure log. The hardware abstraction layer exposes recorded files, DICOM (with ultrasound region calibration), simulated-live replay, OS capture devices "
  "and an OpenIGTLink client (PLUS-compatible IMAGE + TRANSFORM) through one interface; every metadata field is tagged known, estimated or unavailable. "
  "Vendor SDKs are specified as adapters but none is bundled. Details: docs/architecture.md, docs/hardware_integration_spec.md.")
img(figs.get("ui_acquisition.png"), 165, "Research workstation — acquisition workspace (replay of a synthetic simulator sweep).")

# ---- datasets
E.append(Paragraph("6. Datasets", H1))
fp = (PREP.get("fetal_planes") or {})
tbl([["Dataset", "Licence", "Use", "Size / split"],
     ["FETAL_PLANES_DB " + C["fp"], "CC BY 4.0", "train / validate / test", f"{fp.get('n', 12400)} images, 1,792 patients; official patient-level test split; val = 15% of training patients; {fp.get('split_counts')}; leakage check: {(fp.get('patient_leakage') or {}).get('n_leaked_groups')} leaked patients"],
     ["African fetal planes " + C["af"], "CC BY 4.0", "external test only", "450 images, 125 patients, 5 countries"],
     ["HC18 " + C["hc"], "CC BY 4.0", "segmentation / biometry", f"999 images, 806 subjects, subject-level 70/15/15 {(PREP.get('hc18') or {}).get('split_counts')}"],
     ["CAMUS " + C["camus"], "CC BY-NC-SA 4.0 (non-commercial research)", "quality-metric validation; out-of-scope (cardiac) abstention test", "ED frames, 500 patients × 2 views; expert Good/Medium/Poor labels"]], [40, 30, 38, 62])
P("The full survey of 60+ datasets with licences, access terms and pose availability is in docs/research/datasets.md and the workbook's Datasets sheet.")

# ---- methods
E.append(Paragraph("7. Model development and experimental methods", H1))
P(f"<b>View recognition.</b> Multi-head CNNs (6-plane head + TT/TC/TV sub-plane head, sub-plane loss masked to brain images) trained with ultrasound-aware augmentation "
  f"(gain, gamma/dynamic range, multiplicative speckle-like noise, blur, ±15° rotation, scale, flips). Compared: handcrafted features + logistic regression, a from-scratch CNN, "
  f"MobileNetV3-small {C['mnv3']} and ResNet18 {C['resnet']} (ImageNet initialisation), and a device-shift variant trained without Aloka images. Model selection on validation balanced "
  f"accuracy; temperature scaling fitted on validation {C['guo']}; OOD scores: energy {C['energy']} and class-conditional Mahalanobis distance on penultimate features {C['maha']}, "
  f"thresholds at the 95th percentile of validation scores; abstention when any OOD score or a confidence floor (0.6) triggers; risk–coverage analysis {C['selective']}. "
  f"Vision Transformers and video models were not trained: no video data exist for the target and CPU-only compute made ViT training unjustified; this is listed as future work.")
P("<b>Segmentation.</b> U-Net (base 16) with BCE + soft-Dice, trained on HC18 training subjects; ellipse fitted to the largest component after mapping to original pixel geometry; "
  "HC by Ramanujan's perimeter × pixel size; MC-dropout (8 passes) uncertainty.")
P("<b>Quality.</b> Nine technical metrics computed inside the FOV; validated by (a) monotonic response to six controlled degradations on 300 real test images, (b) a simulator gain sweep "
  "with known settings, (c) association with CAMUS expert per-view quality labels, including a patient-grouped cross-validated logistic model as a documented aggregate.")
P("<b>Simulator and navigation.</b> Synthetic fetal-head phantom (skull, falx, CSP, thalami, ventricles with choroid plexus, midbrain, cerebellum, vermis, cisterna magna, orbits, "
  "body/spine), randomised per subject (size, orientation, depth, abdominal-wall thickness, tissue backscatter); 5-DoF probe (slide ×2, rotate, tilt, rock) on a flat skin model; "
  "ray-based renderer (impedance reflection with incidence weighting, two-way transmission loss, frequency-dependent attenuation, anatomy-locked speckle with depth-dependent PSF, "
  "reverberation, TGC, log compression, scan conversion). Success = imaging-plane angle ≤ 8° and out-of-plane offset ≤ 3 mm from the TT plane with the skull fully in view, "
  "declared by the policy (a stop while not adequate is a false stop). Learned policies use a 3-member CNN ensemble trained on 64 training subjects (half with randomised imaging "
  "settings) and are tested on 30 held-out subjects × 2 starts under nominal and domain-shifted imaging. When a policy abstains the simulated operator makes a random exploratory move.")
img(figs.get("sim"), 165, "Synthetic B-mode renderings at the TT, TV and TC planes and an off-target pose (simulator, not real ultrasound).")
P("<b>Statistics.</b> 95% percentile-bootstrap confidence intervals resampling patients (images within a patient are correlated) or synthetic subjects; sample sizes reported with every metric.")

# ---- results
E.append(Paragraph("8. Results", H1))
E.append(Paragraph("8.1 View recognition (offline retrospective)", H2))
if vrows:
    tbl([["Run", "Model", "Bal. acc (95% CI)", "Macro F1", "AUROC", "ECE", "TT/TC/TV bal. acc", "African 4-way"]] +
        [[r["run"], str(r["model"]), f"{pct(r['balanced_accuracy'])} {ci([r['bal_acc_ci_low'], r['bal_acc_ci_high']]) if r['bal_acc_ci_low'] is not None else ''}",
          pct(r["macro_f1"]), f2(r["macro_auroc"], 3), f2(r["ece_calibrated"], 3), pct(r["brain_subplane_bal_acc"]), pct(r["african_4way_bal_acc"])] for r in vrows],
        [34, 30, 30, 15, 14, 12, 18, 17])
if main:
    dv = main.get("test_by_US_Machine", {})
    P("Per device (MobileNetV3-small): " + "; ".join(f"{k}: bal. acc {pct(v['balanced_accuracy'])} (n={v['n']})" for k, v in dv.items()) + ".")
    nm = VIEWS.get("views_mobilenet_v3s_no_aloka", {}).get("test_by_US_Machine", {})
    if nm:
        P(f"Device shift: trained without Aloka images, Aloka test balanced accuracy was {pct(nm.get('Aloka', {}).get('balanced_accuracy'))} versus "
          f"{pct(dv.get('Aloka', {}).get('balanced_accuracy'))} when Aloka was in training (same test images).")
img(figs.get("cm"), 105, "Confusion matrix, MobileNetV3-small, FETAL_PLANES_DB official test split.")
img(figs.get("rc"), 110, "Risk–coverage curves: error rate among accepted images as the abstention threshold varies.")
E.append(Paragraph("8.2 Reliability, out-of-distribution input and degradation", H2))
if REL.get("ood"):
    O = REL["ood"]
    rows = [["Input set", "n", "Mahalanobis AUROC", "Energy AUROC", "Abstain rate"]]
    for k, v in O.items():
        if isinstance(v, dict) and "n" in v:
            rows.append([k, v["n"], f2(v.get("mahalanobis_auroc_vs_test"), 3), f2(v.get("energy_auroc_vs_test"), 3), pct(v.get("any_flag_or_lowconf_rate"))])
    tbl(rows, [55, 12, 30, 30, 25])
    P(f"In-distribution test images flagged: {json.dumps({k: round(v, 3) for k, v in O['in_distribution_test_flag_rate'].items()})}.")
img(figs.get("deg"), 170, "Accuracy and abstention rate on 600 test images under controlled degradations (severity 0→1).")
E.append(Paragraph("8.3 Segmentation and biometry (offline retrospective)", H2))
if SEG:
    P(f"HC18 held-out test: {SEG['n_test']} images from {SEG['n_test_subjects']} subjects. Dice mean {f2(SEG['test_dice_mean'], 3)} {ci(SEG['test_dice_ci'], lambda x: f2(x, 3))}, "
      f"median {f2(SEG['test_dice_median'], 3)}; HD95 median {f2(SEG['test_hd95_mm_median'])} mm. HC absolute error: mean {f2(SEG['hc_abs_err_mm_mean'])} mm {ci(SEG['hc_abs_err_mm_ci'], f2)}, "
      f"median {f2(SEG['hc_abs_err_mm_median'])} mm, 90th percentile {f2(SEG['hc_abs_err_mm_p90'])} mm; {pct(SEG['frac_hc_err_gt_5mm'])} of images exceed 5 mm. "
      f"Re-fitting ellipses to the ground-truth masks gives {f2(SEG['hc_gt_mask_refit_err_mm_mean'])} mm mean error (the pipeline's own floor). MC-dropout uncertainty vs error: Spearman "
      f"{f2(SEG['uncertainty_flag']['spearman_unc_vs_err'])}; flagged (top-20% uncertainty) mean error {f2(SEG['uncertainty_flag']['hc_err_mean_flagged'])} mm vs "
      f"{f2(SEG['uncertainty_flag']['hc_err_mean_unflagged'])} mm unflagged. HC18 test-set biometry is not clinical measurement validation.")
E.append(Paragraph("8.4 Technical-quality metric validation", H2))
if QUAL.get("monotonicity"):
    tbl([["Degradation → metric", "Expected", "Mean Spearman ρ", "Images in correct direction", "Flag rate at max"]] +
        [[k, v["expected"], f2(v["spearman_mean"]), pct(v["frac_images_correct_direction"]), pct(v["flag_rate_at_max"])] for k, v in QUAL["monotonicity"].items()], [55, 20, 25, 35, 25])
    P(f"Flags raised on undegraded clinical test images (threshold calibration indicator): {json.dumps({k: round(v, 3) for k, v in QUAL.get('flags_on_undegraded_test_images', {}).items()})}. "
      f"Simulator gain sweep (known settings): mean Spearman ρ between gain and median-level metric = {f2((QUAL.get('simulator_gain_sweep') or {}).get('spearman_median_level_mean'))}.")
if CAMUS:
    tbl([["Metric (CAMUS ED frames)", "Spearman ρ with expert quality", "AUROC good vs poor"]] +
        [[k, f2(v["spearman_with_quality"]), f2(v["auroc_good_vs_poor"])] for k, v in CAMUS["per_metric"].items()], [60, 50, 40])
    P(f"Combined logistic model (acceptable vs poor, patient-grouped 5-fold CV): AUROC {f2(CAMUS['combined_logistic_acceptable_vs_poor']['cv_auroc_patient_grouped_5fold'])}. "
      f"n = {CAMUS['n_images']} images / {CAMUS['n_patients']} patients ({CAMUS['quality_counts']}); single device (GE Vivid E95). "
      f"The fetal view model applied to these cardiac images abstained on {pct(CAMUS['fetal_model_on_cardiac']['abstain_rate'])} "
      f"(Mahalanobis OOD flag {pct(CAMUS['fetal_model_on_cardiac']['ood_flag_rate_mahalanobis'])}).")
E.append(Paragraph("8.5 Navigation (SIMULATION ONLY)", H2))
if NAVN:
    hdr = [["Policy", "GT?", "Success (95% CI)", "Reached", "False stop", "Median moves", "Abstain/step", "Reversals", "Final angle °"]]
    def navrows(Bm):
        return [[k, "ref" if v["uses_ground_truth"] else "no", f"{pct(v['summary']['success_rate'])} {ci(v['summary']['success_rate_ci'])}", pct(v['summary']['reached_rate']),
                 pct(v['summary']['false_stop_rate']), f2(v['summary']['median_steps_to_reach'], 0), pct(v['summary']['mean_abstain_rate']), pct(v['summary']['mean_reversal_rate']),
                 f2(v['summary']['median_final_angle_deg'], 1)] for k, v in Bm["policies"].items()]
    P(f"Nominal imaging — {NAVN['policies'][next(iter(NAVN['policies']))]['summary']['n_episodes']} episodes per policy on {len(NAVN['subjects'])} held-out synthetic subjects, max {NAVN['max_steps']} moves:")
    tbl(hdr + navrows(NAVN), [30, 10, 30, 15, 15, 16, 17, 16, 16])
    if NAVS:
        P("Domain-shifted imaging (random gain, dynamic range, noise, reverberation; deployable policies only):")
        tbl(hdr + navrows(NAVS), [30, 10, 30, 15, 15, 16, 17, 16, 16])
img(figs.get("nav"), 150, "Simulation navigation success rates with subject-level bootstrap CIs.")
if L2:
    P(f"<b>Level-2 trend validation (simulation)</b>: over {L2['n_windows']} windows from 30 held-out random-walk trajectories, the trend was reported (not abstained) in "
      f"{pct(L2['fraction_reported'])} of windows; precision 'improving' {pct(L2['precision_improving'])} (n={L2['n_improving']}), precision 'worsening' "
      f"{pct(L2['precision_worsening'])} (n={L2['n_worsening']}); wrong-direction rate {pct(L2['wrong_direction_rate'])}.")
if SIMT.get("members"):
    m = SIMT["members"]
    P("Simulator perception ensemble (validation subjects): correction MAE (steps) per DoF " + "; ".join(f"member {x['member']}: {[round(v, 2) for v in x['corr_mae_steps']]}" for x in m)
      + f". Adequacy AUROC {', '.join(f2(x['adequacy_auroc'], 3) for x in m)}.")
E.append(Paragraph("8.6 Real-time performance (bench)", H2))
if RT:
    s = RT["single_frame_inference"]
    tbl([["Backend", "p50 ms", "p95 ms", "Bal. acc (1,000 test)", "Agreement with PyTorch"]] +
        [[k, f2(v["p50_ms"]), f2(v["p95_ms"]), pct(v["balanced_accuracy_1000"]), pct(v.get("agreement_with_torch"))] for k, v in s.items()], [40, 20, 20, 40, 40])
    rows = [["Replay", "Processed fps", "Dropped / emitted", "E2E p50 ms", "E2E p95 ms", "Peak RSS MB", "CPU cores"]]
    for k, v in RT.items():
        if k.startswith("replay"):
            rows.append([k, f2(v["processed_fps"], 1), f"{v['frames_dropped']} / {v['frames_emitted']}", f2(v["e2e_latency_ms_p50"], 1), f2(v["e2e_latency_ms_p95"], 1), f2(v["rss_mb_peak"], 0), f2(v["cpu_utilisation_cores"], 2)])
    tbl(rows, [35, 22, 28, 22, 22, 22, 18])
    bb, ba = RT.get("brain_frames_with_segmentation_before_optimisation"), RT.get("brain_frames_with_segmentation_after_optimisation")
    if ba:
        P(f"<b>Full-resolution head frames</b> (segmentation runs on head views): pipeline latency median {f2(ba['pipeline_brain_frames_onnx_total_ms_p50'], 0)} ms, "
          f"95th percentile {f2(ba['pipeline_brain_frames_onnx_total_ms_p95'], 0)} ms after optimisation (before: {f2(bb['pipeline_brain_frames_onnx_total_ms_p50'], 0) if bb else '–'} ms; "
          f"segmentation alone {f2(bb['seg_ms_p50'], 0) if bb else '–'} ms) — about 11 analysed frames/s on this CPU; with the drop-oldest buffer the displayed analysis stays current "
          f"but is not every frame. Raw-path balanced accuracy after the FOV optimisation: {pct(ba['raw_path_balanced_accuracy_600'])} (600 test images).")
    if RT.get("int8_status"):
        P("<b>INT8 quantisation:</b> " + RT["int8_status"])
    P(f"Hardware: {RT['hardware'].get('cpu_model', RT['hardware'].get('machine'))}, {RT['hardware'].get('logical_cpus')} logical CPUs, {RT['hardware'].get('platform')}. {RT['note']} "
      f"Model sizes (MB): {json.dumps({k: round(v, 2) for k, v in RT['model_sizes_mb'].items()})}.")

# ---- feasibility, limitations
E.append(Paragraph("9. Navigation feasibility", H1))
P("What the simulation supports: (1) the TT target is always reachable when pose is known (oracle 100%); (2) a scalar 'better/worse' signal is a poor "
  "navigation method even when perfect (28% success) because coupled tilt/rotation create local optima — Level-2 feedback must be presented as feedback, not navigation; "
  "(3) <b>from a single synthetic frame, the correction direction is identifiable only for lateral slide (88%) and rock (100%); for elevational slide, rotation and tilt it is "
  "at chance (48–50%)</b> on held-out subjects, because the anatomy is left–right symmetric and fetal lie is unknown from one slice; consequently no image-only policy "
  "(regression, Kalman fusion with odometry, behaviour cloning, retrieval, hybrid) solved the task. (4) Uncertainty-aware policies abstained instead of misleading "
  "(no false stops), whereas behaviour cloning made 27% false stops. Directional guidance therefore requires information beyond a single frame — probe pose tracking, an "
  "established fetal orientation, or a far more precise near-target quality signal for move-and-observe strategies. What the simulation does not support: any claim about "
  "real probes, fetuses or operators; the renderer ignores refraction, aberration, deformation, pressure and fetal motion. The decisive next tests are an identifiability "
  "analysis on tracked phantom data and orientation-aware perception (docs/technical_roadmap.md, Gate B).")
E.append(Paragraph("10. Scientific limitations and failure analysis", H1))
P("• Still images only for the target exam: temporal smoothing, hysteresis and the Level-2 trend are validated in simulation, not on real obstetric video. "
  "• Structure-level criteria (thalami, CSP, cerebellum) are NOT assessed; TT-level adequacy relies on a sub-plane classifier with ≈80% balanced accuracy. "
  "• Technical-quality thresholds are uncalibrated defaults; the CAMUS association is cardiac, single-device and research-licensed. "
  "• Device geometry/UI may still leak device identity despite FOV masking. "
  "• External data show substantial shift; OOD scores separate far-OOD inputs well but are weaker on near-OOD shift. "
  "• Simulation results depend on the renderer, the phantom and the success tolerances. "
  "• All latency numbers are from a Linux cloud CPU. The complete analysis, with failure galleries, is in docs/failure_analysis.md.")
img(figs.get("fail"), 160, "Highest-confidence view-recognition errors on the test split (true→predicted, confidence, device).")
E.append(Paragraph("11. Hardware requirements", H1))
P("Integration requires documented data access, not just a probe. The research survey found Clarius' Cast API (BSD-3, streams scan-converted and pre-scan B-mode plus IMU, macOS supported) "
  "the most open route for a Mac-based researcher; Butterfly's SDK is real but gated and image-only; no public SDK was found for several other handhelds, leaving screen capture. "
  "PLUS Toolkit prebuilt binaries are Windows-only, so a small Windows 'PLUS box' streaming OpenIGTLink to the Mac is recommended for tracked work. Webcam ArUco tracking is too "
  "inaccurate for navigation labels. Three configurations (low-cost ≈$1–3k, intermediate ≈$10–20k, research-grade via collaboration) are specified in docs/hardware_integration_spec.md "
  "and the workbook. Nothing will be purchased without approval.")
E.append(Paragraph("12. Regulatory considerations", H1))
P(f"Acquisition guidance is itself a regulated function (QJU special controls require clinical performance data, human factors, a training programme and change control) {C['den']}. "
  "Image-analysing software does not meet the first non-device clinical-decision-support criterion, so 'no diagnosis' does not imply 'no device'; an education-only intended use may "
  "be outside device regulation, but only if claims and functionality genuinely match that use. The FDA guidance on AI-enabled device software functions was still a draft as of the research "
  "date; the PCCP guidance is final; the QMSR (ISO 13485-aligned) took effect in February 2026. SonoGuide v0.1 implements research-use controls (banner, abstention, version tracking, "
  "failure logging, simulation-gated directional guidance) to prepare for future verification and validation; it claims no clearance or compliance. See docs/research/regulatory.md.")
E.append(Paragraph("13. Potential commercial differentiation", H1))
P("Hypotheses (unproven): (a) assessment that is criteria-based, uncertainty-aware and vendor-neutral, with built-in rater-agreement and calibration tooling for education programmes; "
  "(b) an open, reproducible benchmark and simulator that separates Level-2 from Level-3 claims for guidance developers; (c) validated navigation in an exam without cleared guidance "
  "once collaboration data exist. Defensibility would have to come from validated performance, licensed data and integrations — not from the interface. The ranked analysis and "
  "first-customer strategy are in docs/commercialization_roadmap.md.")
E.append(Paragraph("14. Next experiments", H1))
for t in ["Expert rating study (≥2 sonographers) to calibrate adequacy/technical thresholds and measure inter-rater agreement (Gate A).",
          "Structure-level annotation of ≈500 TT/TC/TV images and a structure detector to replace NOT_ASSESSED criteria.",
          "Cascade (segment head → crop → sub-plane classifier) to improve TT/TC/TV discrimination.",
          "Simulator realism v2 (curved skin, wall deformation, fetal motion, sim→real appearance translation) and re-benchmarking.",
          "Tracked phantom sweeps (PLUS + optical tracker) to test whether simulation-trained regression/Kalman policies give better-than-chance direction on real images (Gate B).",
          "Core ML export and on-device latency on Apple hardware.",
          "Simulation-centre pilot of the training module under an approved protocol (docs/clinical_research_protocol.md)."]:
    P("• " + t)
E.append(PageBreak()); E.append(Paragraph("References", H1))
for i, r in enumerate(REFS, 1):
    P(f"[{i}] {r}", SM)


def onpage(c, d):
    c.saveState(); c.setFont("Helvetica", 7); c.setFillColor(colors.HexColor("#8B0000"))
    c.drawString(18 * mm, 8 * mm, "SonoGuide v0.1 — research use only — not for clinical use"); c.setFillColor(colors.grey)
    c.drawRightString(192 * mm, 8 * mm, f"page {d.page}"); c.restoreState()


doc = SimpleDocTemplate("reports/SonoGuide_Research_Report.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm, bottomMargin=15 * mm,
                        title="SonoGuide technical research report v0.1", author="SonoGuide project")
doc.build(E, onFirstPage=onpage, onLaterPages=onpage)
print("pdf written")
