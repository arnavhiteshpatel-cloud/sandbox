"""SonoGuide research workstation — FastAPI backend.

Run:  sonoguide serve   (or: python -m sonoguide.app.server)   → http://127.0.0.1:8765
Binds to localhost by default. Research use only; not for clinical use.
"""
from __future__ import annotations

import base64
import glob
import io
import json
import os
import shutil
import threading
import time
import uuid
from typing import Dict, List, Optional

import cv2
import numpy as np
import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal
from collections import OrderedDict

from .. import RESEARCH_USE_NOTICE, __version__
from ..core.types import AcquisitionMode, Frame, MetaField
from ..ingest import adapter_catalog, open_source

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STATIC = os.path.join(os.path.dirname(__file__), "static")
SESS_DIR = os.path.join(ROOT, "sessions")
UPLOADS = os.path.join(SESS_DIR, "uploads")
DEMO_DIR = os.path.join(ROOT, "data", "demo")
os.makedirs(UPLOADS, exist_ok=True)

app = FastAPI(title="SonoGuide Research Workstation", version=__version__)
app.mount("/static", StaticFiles(directory=STATIC), name="static")
_lock = threading.RLock()
ALLOWED_SOURCE_DIRS = [os.path.realpath(DEMO_DIR), os.path.realpath(UPLOADS)]
MAX_FRAMES = 3000
MAX_UPLOAD_BYTES = 500 * 1024 * 1024
ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1", "testserver"}


@app.middleware("http")
async def host_check(request, call_next):
    """Reject non-local Host headers (mitigates DNS rebinding against a localhost server)."""
    h = request.headers.get("host") or ""
    host = h[1:h.index("]")] if h.startswith("[") and "]" in h else h.rsplit(":", 1)[0]
    if host not in ALLOWED_HOSTS and not os.environ.get("SONOGUIDE_ALLOW_ANY_HOST"):
        return JSONResponse({"detail": "host not allowed"}, status_code=403)
    return await call_next(request)


def _bounded_put(store, key, value, limit: int = 50):
    store[key] = value
    while len(store) > limit:
        store.popitem(last=False)


def _allowed_source(uri: str) -> bool:
    if "://" in uri or uri.startswith("capture:"):
        return False
    rp = os.path.realpath(uri)
    inside = any(os.path.commonpath([rp, d]) == d for d in ALLOWED_SOURCE_DIRS)
    return inside and os.path.exists(rp)


def b64png(img: np.ndarray) -> str:
    ok, buf = cv2.imencode(".png", img)
    return base64.b64encode(buf.tobytes()).decode()


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, (np.floating,)):
        v = float(o); return None if not np.isfinite(v) else v
    if isinstance(o, float):
        return None if not np.isfinite(o) else o
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return _jsonable(o.tolist())
    return o


# ---------------------------------------------------------------------------- engine
_engine_cache: Dict[str, object] = {}


def get_engine(mode=AcquisitionMode.RECORDED):
    from ..pipeline import AnalysisEngine
    return AnalysisEngine(mode=mode, failure_log=os.path.join(SESS_DIR, "failure_log.jsonl"))


# ---------------------------------------------------------------------------- sessions
class Session:
    def __init__(self, source_uri: str, label: str):
        self.id = uuid.uuid4().hex[:10]
        self.source_uri = source_uri
        self.label = label
        self.src = open_source(source_uri)
        self.frames: List[Frame] = []
        for f in self.src.frames():
            self.frames.append(f)
            if len(self.frames) >= MAX_FRAMES:
                break
        if not self.frames:
            raise ValueError("source has no frames")
        self.engine = get_engine()
        self.results: List[Dict] = []
        self.created = time.time()
        sp = self.src.metadata.pixel_spacing
        v = sp.value if sp.is_known else None
        self.pixel_spacing = (tuple(float(x) for x in v) if isinstance(v, (list, tuple)) else (float(v), float(v))) if v else None

    def analyse_upto(self, i: int):
        while len(self.results) <= i:
            k = len(self.results)
            self.results.append(_jsonable(self.engine.process(self.frames[k], self.pixel_spacing)))

    def summary(self) -> Dict:
        r = self.results
        acq = [x["temporal"]["acquired"] for x in r]
        return {"id": self.id, "label": self.label, "source": os.path.basename(self.source_uri), "created": self.created,
                "n_frames": len(self.frames), "n_analysed": len(r), "mode": "recorded",
                "fraction_target_acquired": float(np.mean(acq)) if acq else None,
                "abstain_rate": float(np.mean([x["reliability"]["abstain"] for x in r])) if r else None,
                "metadata": self.src.metadata.to_dict()}


SESSIONS = OrderedDict()


class NewSession(BaseModel):
    source: str
    label: Optional[str] = None


@app.get("/", response_class=HTMLResponse)
def index():
    return open(os.path.join(STATIC, "index.html")).read()


@app.get("/api/status")
def status():
    models = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "models", "*.pt"))) + sorted(glob.glob(os.path.join(ROOT, "models", "simnet", "*.pt"))):
        models[os.path.relpath(p, ROOT)] = {"size_mb": round(os.path.getsize(p) / 1e6, 2), "modified": os.path.getmtime(p)}
    return {"version": __version__, "notice": RESEARCH_USE_NOTICE, "models": models,
            "modes": {"recorded": "available", "simulation": "available (synthetic phantom)",
                      "live": "frame grabber / OpenIGTLink inputs implemented; no device validated"}}


@app.get("/api/sources")
def sources():
    out = []
    for p in sorted(glob.glob(os.path.join(DEMO_DIR, "*"))):
        if p.endswith(".json"):
            continue
        sc = os.path.splitext(p)[0] + ".json"
        desc = json.load(open(sc)).get("description", "") if os.path.exists(sc) else ""
        out.append({"uri": p, "name": os.path.basename(p), "kind": "demo", "description": desc})
    for p in sorted(glob.glob(os.path.join(UPLOADS, "*"))):
        out.append({"uri": p, "name": os.path.basename(p), "kind": "upload", "description": "user upload"})
    return out


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    name = os.path.basename(file.filename or "upload.bin").replace(" ", "_")
    dst = os.path.join(UPLOADS, f"{uuid.uuid4().hex[:6]}_{name}")
    n = 0
    with open(dst, "wb") as fh:
        while chunk := file.file.read(1 << 20):
            n += len(chunk)
            if n > MAX_UPLOAD_BYTES:
                fh.close(); os.remove(dst)
                raise HTTPException(413, "upload too large")
            fh.write(chunk)
    return {"uri": dst, "name": os.path.basename(dst)}


@app.post("/api/session")
def new_session(req: NewSession):
    uri = req.source
    if not _allowed_source(uri):
        raise HTTPException(400, "source must be a file inside data/demo or sessions/uploads (no URLs or devices via the web API)")
    try:
        s = Session(uri, req.label or os.path.basename(uri))
    except Exception as e:
        raise HTTPException(400, f"could not open source: {e}")
    _bounded_put(SESSIONS, s.id, s, 20)
    return _jsonable({"id": s.id, "n_frames": len(s.frames), "describe": s.src.describe()})


@app.get("/api/session/{sid}/frame/{i}")
def session_frame(sid: str, i: int):
    s = SESSIONS.get(sid)
    if s is None:
        raise HTTPException(404, "no such session")
    i = max(0, min(i, len(s.frames) - 1))
    with _lock:
        s.analyse_upto(i)
    r = dict(s.results[i])
    img = s.frames[i].image
    r["image_png"] = b64png(img)
    r["image_shape"] = list(img.shape)
    return r


@app.get("/api/session/{sid}/timeline")
def session_timeline(sid: str):
    s = SESSIONS.get(sid)
    if s is None:
        raise HTTPException(404)
    r = s.results
    g = lambda f: [f(x) for x in r]
    return _jsonable({"n_frames": len(s.frames), "n_analysed": len(r),
                      "target_prob": g(lambda x: x["temporal"]["target_prob"]),
                      "smoothed": g(lambda x: x["temporal"]["smoothed_target_prob"]),
                      "acquired": g(lambda x: x["temporal"]["acquired"]),
                      "abstain": g(lambda x: x["reliability"]["abstain"]),
                      "contrast": g(lambda x: x["technical"]["contrast"]),
                      "echo_fill": g(lambda x: x["technical"]["echo_fill"]),
                      "motion": g(lambda x: x["technical"]["motion"]),
                      "top_plane": g(lambda x: (x.get("view") or {}).get("top_plane"))})


@app.get("/api/session/{sid}/export")
def session_export(sid: str):
    s = SESSIONS.get(sid)
    if s is None:
        raise HTTPException(404)
    with _lock:
        s.analyse_upto(len(s.frames) - 1)
    payload = {"summary": s.summary(), "frames": s.results}
    path = os.path.join(SESS_DIR, f"session_{s.id}.json")
    json.dump(_jsonable(payload), open(path, "w"), indent=1)
    return FileResponse(path, filename=os.path.basename(path), media_type="application/json")


@app.get("/api/session/{sid}/report")
def session_report(sid: str):
    s = SESSIONS.get(sid)
    if s is None:
        raise HTTPException(404)
    with _lock:
        s.analyse_upto(len(s.frames) - 1)
    from ..reporting.session_report import session_pdf
    path = os.path.join(SESS_DIR, f"session_{s.id}.pdf")
    session_pdf(s.summary(), s.results, [f.image for f in s.frames], path)
    return FileResponse(path, filename=os.path.basename(path), media_type="application/pdf")


@app.get("/api/sessions")
def sessions():
    return _jsonable([s.summary() for s in SESSIONS.values()])


# ---------------------------------------------------------------------------- simulator
class SimState:
    def __init__(self, subject_seed: int, seed: int, policy: str = "sequential_kf", start_range=None):
        from ..nav.data import NAV_GEOMETRY
        from ..sim.env import NavigationEnv
        from ..sim.render import ProbeGeometry
        self.env = NavigationEnv(ProbeGeometry(out_size=256), start_range=start_range, max_steps=10_000)
        self.nav_env = NavigationEnv(NAV_GEOMETRY)   # low-res render the policy was trained on
        self.obs = self.env.reset(seed, subject_seed=subject_seed)
        self.nav_env.phantom = self.env.phantom
        self.policy = None
        self.policy_name = policy
        self.scores: List[float] = []
        nets = _simnets()
        if nets:
            from ..nav.policies import SequentialKFPolicy, RegressionPolicy, BehaviorCloningPolicy
            cls = {"sequential_kf": SequentialKFPolicy, "regression": RegressionPolicy, "behavior_cloning": BehaviorCloningPolicy}[policy]
            self.policy = cls(nets); self.policy.reset(np.random.default_rng(seed))
        self.last_policy = None
        self.trail: List[Dict] = []

    def policy_step(self):
        if self.policy is None:
            return None
        self.nav_env.pose = self.env.pose
        o = self.nav_env._observe(None)
        out = self.policy.act(o.image)
        from ..nav.models import run_nets
        self.scores.append(float(run_nets(_simnets(), o.image[None])["close"][0]))
        self.last_policy = out
        return out


_SIMNETS = None


def _simnets():
    global _SIMNETS
    if not _SIMNETS:  # retry until trained models exist
        from ..nav.models import load_ensemble
        _SIMNETS = load_ensemble(os.path.join(ROOT, "models", "simnet"))
    return _SIMNETS


SIMS = OrderedDict()


class NewSim(BaseModel):
    subject_seed: Optional[int] = None
    seed: Optional[int] = None
    policy: Literal["sequential_kf", "regression", "behavior_cloning"] = "sequential_kf"


class SimAction(BaseModel):
    action: int = Field(ge=0, le=9)


def sim_payload(sid: str, st: SimState, policy_out=None) -> Dict:
    from ..guidance.engine import build_guidance
    from ..quality.temporal import relative_trend
    from ..sim.phantom import STRUCTURES
    from ..sim.probe import ACTION_NAMES, ACTION_TEXT
    o = st.obs
    gt = o.gt
    s = st.env.phantom.subject
    trend = relative_trend(st.scores, window=4, min_delta=0.3) if st.scores else None
    desc = {"plane_angle_ok": "Imaging plane within 8° of the TT plane", "plane_offset_ok": "Out-of-plane offset within 3 mm",
            "head_fully_in_fov": "Whole skull inside the field of view", "thalami_visible": "Thalami visible",
            "csp_visible": "Cavum septi pellucidi visible", "cerebellum_absent": "Cerebellum not visible"}
    adequacy = {"adequate": gt.adequate, "criteria": [{"key": k, "description": desc.get(k, k.replace("_", " ")), "status": "pass" if v else "fail"}
                                                      for k, v in gt.criteria.items()], "visible": [k for k, v in gt.visible.items() if v > 0.001],
                "missing": [k for k in ("thalamus", "csp") if gt.visible[k] <= 0.001]}
    g = build_guidance(AcquisitionMode.SIMULATION, adequacy, trend, False, [], policy_out)
    # overlay contours of key structures
    contours = {}
    for name in ("skull", "thalamus", "csp", "cerebellum", "lateral_ventricle", "choroid_plexus", "orbit"):
        from ..sim.phantom import SID
        m = (gt.structures == SID[name]).astype(np.uint8)
        if m.any():
            cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            contours[name] = [c[:, 0, :].tolist() for c in cs if len(c) > 2]
    tgt = gt.target
    return _jsonable({"id": sid, "mode": "simulation", "image_png": b64png(o.image), "step": o.step,
                      "pose": gt.pose.to_dict(), "target_pose": tgt.to_dict(),
                      "errors": {"plane_angle_deg": gt.plane_angle_deg, "plane_offset_mm": gt.plane_dist_mm},
                      "adequate": gt.adequate, "criteria": gt.criteria, "visible": gt.visible, "contours": contours,
                      "head_center": s.head_center_w.tolist(), "head_axes": s.R_head.T.tolist(), "bpd_mm": s.bpd_mm,
                      "guidance": g.to_dict(), "trend": trend, "policy": policy_out, "policy_name": st.policy_name,
                      "actions": [{"id": i, "name": n, "text": ACTION_TEXT[n]} for i, n in enumerate(ACTION_NAMES)],
                      "trail": st.env.history[-200:],
                      "disclaimer": "Synthetic phantom + ray-based renderer. Ground truth shown because this is a simulator."})


@app.post("/api/sim/new")
def sim_new(req: NewSim):
    rng = np.random.default_rng()
    subj = req.subject_seed if req.subject_seed is not None else int(rng.integers(1000, 1500))
    seed = req.seed if req.seed is not None else int(rng.integers(0, 10**6))
    sid = uuid.uuid4().hex[:8]
    with _lock:
        st = SimState(subj, seed, req.policy)
        _bounded_put(SIMS, sid, st, 50)
        return sim_payload(sid, st, st.policy_step())


@app.post("/api/sim/{sid}/action")
def sim_action(sid: str, req: SimAction):
    st = SIMS.get(sid)
    if st is None:
        raise HTTPException(404)
    with _lock:
        if st.policy is not None:
            st.policy.observe_action(req.action)
        st.obs, *_ = st.env.step(req.action)
        return sim_payload(sid, st, st.policy_step())


@app.post("/api/sim/{sid}/auto")
def sim_auto(sid: str, steps: int = 1):
    """Level-4 closed loop (simulation only): execute the policy's recommendation."""
    st = SIMS.get(sid)
    if st is None:
        raise HTTPException(404)
    with _lock:
        out = st.last_policy or st.policy_step()
        for _ in range(max(1, min(steps, 50))):
            if out is None or out.get("stop"):
                break
            if out.get("hold"):
                out = st.policy_step()
                continue
            a = out["action"] if not out.get("abstain") else int(np.random.default_rng().integers(0, 10))
            st.policy.observe_action(a)
            st.obs, *_ = st.env.step(a)
            out = st.policy_step()
        return sim_payload(sid, st, out)


# ---------------------------------------------------------------------------- training
from ..training.module import EXERCISES, TrainingStore, score_attempt  # noqa: E402

TSTORE = TrainingStore()
TRAIN_SIMS = OrderedDict()


class StartTraining(BaseModel):
    learner: str = Field(max_length=40)
    exercise: str = "tt_standard"


@app.get("/api/training/exercises")
def training_exercises():
    return EXERCISES


@app.post("/api/training/start")
def training_start(req: StartTraining):
    if req.exercise not in EXERCISES:
        raise HTTPException(400, "unknown exercise")
    a = TSTORE.new(req.learner.strip()[:40] or "anonymous", req.exercise)
    st = SimState(a.subject_seed, a.seed, start_range=EXERCISES[req.exercise]["start_range"])
    _bounded_put(TRAIN_SIMS, a.attempt_id, st, 50)
    p = sim_payload(a.attempt_id, st, st.policy_step())
    p["exercise"] = EXERCISES[req.exercise]
    return p


@app.post("/api/training/{aid}/move")
def training_move(aid: str, req: SimAction):
    st = TRAIN_SIMS.get(aid) if aid.isalnum() else None
    if st is None:
        raise HTTPException(404)
    a = TSTORE.load(aid)
    if st.policy is not None:
        st.policy.observe_action(req.action)
    st.obs, *_ = st.env.step(req.action)
    a.events.append({"type": "move", "action": req.action, "t": time.time(), "adequate": st.obs.gt.adequate,
                     "angle": st.obs.gt.plane_angle_deg, "dist": st.obs.gt.plane_dist_mm})
    TSTORE.save(a)
    p = sim_payload(aid, st, st.policy_step())
    p["exercise"] = EXERCISES[a.exercise]
    return p


@app.post("/api/training/{aid}/submit")
def training_submit(aid: str):
    st = TRAIN_SIMS.get(aid)
    if st is None:
        raise HTTPException(404)
    a = TSTORE.load(aid)
    a.finished = time.time()
    gt = st.obs.gt
    a.score = score_attempt(a.events, {"adequate": gt.adequate, "angle": gt.plane_angle_deg, "dist": gt.plane_dist_mm}, a.started, a.finished)
    TSTORE.save(a)
    return _jsonable(a.score)


class Note(BaseModel):
    author: str = Field(max_length=40)
    text: str = Field(max_length=2000)


@app.post("/api/training/{aid}/note")
def training_note(aid: str, n: Note):
    if not aid.isalnum():
        raise HTTPException(400)
    a = TSTORE.load(aid)
    a.instructor_notes.append({"author": n.author, "text": n.text, "t": time.time()})
    TSTORE.save(a)
    return {"ok": True}


@app.get("/api/training/attempts")
def training_attempts():
    return _jsonable(TSTORE.all())


@app.get("/api/training/progress/{learner}")
def training_progress(learner: str):
    return _jsonable(TSTORE.progress(learner))


# ---------------------------------------------------------------------------- datasets / experiments
@app.get("/api/datasets")
def datasets_info():
    from .. import datasets as D
    out = {"registry": {k: v.__dict__ for k, v in D.REGISTRY.items()}, "survey": []}
    p = os.path.join(ROOT, "data", "tables", "datasets.csv")
    if os.path.exists(p):
        out["survey"] = pd.read_csv(p).fillna("").to_dict("records")
    stats = {}
    for key, tag in (("fetal_planes", "160"), ("african_planes", "160"), ("hc18", "256x176")):
        cp = os.path.join(D.PROC, f"{key}_{tag}.csv")
        if os.path.exists(cp):
            df = pd.read_csv(cp)
            st = {"n_images": len(df)}
            for col in ("Plane", "US_Machine", "split", "Center", "Brain_plane"):
                if col in df:
                    st[col] = df[col].value_counts().to_dict()
            stats[key] = st
    out["processed_stats"] = stats
    return _jsonable(out)


@app.get("/api/datasets/{key}/samples")
def dataset_samples(key: str, cls: Optional[str] = None, n: int = 12, split: Optional[str] = None):
    from .. import datasets as D
    tag = {"fetal_planes": "160", "african_planes": "160", "hc18": "256x176"}.get(key)
    if tag is None:
        raise HTTPException(404)
    arr, df = D.load_processed(key, tag)
    m = np.ones(len(df), bool)
    if cls and "Plane" in df:
        m &= (df.Plane == cls).to_numpy()
    if split and "split" in df:
        m &= (df.split == split).to_numpy()
    idx = np.where(m)[0]
    idx = np.random.default_rng().choice(idx, min(n, len(idx)), replace=False) if len(idx) else idx
    return [{"png": b64png(arr["images"][i]), "meta": _jsonable(df.iloc[i].to_dict())} for i in idx]


def _load_json(p):
    try:
        return json.load(open(p))
    except Exception:
        return None


@app.get("/api/experiments")
def experiments():
    R = os.path.join(ROOT, "results")
    views = {}
    for p in glob.glob(os.path.join(R, "views", "*", "metrics.json")):
        d = _load_json(p) or {}
        t = d.get("test_plane", {})
        views[os.path.basename(os.path.dirname(p))] = _jsonable({
            "arch": (d.get("config") or {}).get("arch", "handcrafted+logreg"), "n_params": d.get("n_params"),
            "train_time_s": d.get("train_time_s") or t.get("train_time_s"),
            "balanced_accuracy": t.get("balanced_accuracy"), "balanced_accuracy_ci": t.get("balanced_accuracy_ci"),
            "macro_f1": t.get("macro_f1"), "ece": t.get("ece"), "brier": t.get("brier"), "auroc": t.get("macro_auroc"),
            "n_test": t.get("n"), "brain": (d.get("test_brain") or {}).get("balanced_accuracy"),
            "external_african_4way": ((d.get("external_african") or {}).get("four_way_restricted") or {}).get("balanced_accuracy"),
            "by_device": d.get("test_by_US_Machine"), "confusion": t.get("confusion"), "classes": t.get("class_names"),
            "risk_coverage": d.get("test_plane_risk_coverage")})
    return _jsonable({"views": views,
                      "view_reliability": {os.path.basename(os.path.dirname(p)): _load_json(p) for p in glob.glob(os.path.join(R, "views", "*", "reliability_ood_robustness.json"))},
                      "segmentation": _load_json(os.path.join(R, "seg", "metrics.json")),
                      "quality": _load_json(os.path.join(R, "quality", "degradation_validation.json")),
                      "quality_camus": _load_json(os.path.join(R, "quality", "camus_quality_association.json")),
                      "nav_nominal": _strip_eps(_load_json(os.path.join(R, "nav", "benchmark_nominal.json"))),
                      "nav_shifted": _strip_eps(_load_json(os.path.join(R, "nav", "benchmark_shifted.json"))),
                      "level2": _load_json(os.path.join(R, "nav", "level2_validation.json")),
                      "realtime": _load_json(os.path.join(R, "realtime", "benchmark.json"))})


def _strip_eps(d):
    if not d:
        return d
    d = dict(d); d["policies"] = {k: {kk: vv for kk, vv in v.items() if kk != "episodes"} for k, v in d["policies"].items()}
    return d


@app.get("/api/failures")
def failures():
    d = _load_json(os.path.join(ROOT, "results", "failures", "view_failures.json")) or {}
    for c in d.get("highest_confidence_errors", []):
        p = os.path.join(ROOT, "results", "failures", c["file"])
        c["png"] = base64.b64encode(open(p, "rb").read()).decode() if os.path.exists(p) else None
    seg = os.path.join(ROOT, "results", "seg", "hc18_test_cases.csv")
    if os.path.exists(seg):
        d["seg_worst"] = pd.read_csv(seg).sort_values("hc_abs_err_mm", ascending=False).head(12).to_dict("records")
    log = os.path.join(SESS_DIR, "failure_log.jsonl")
    d["runtime_abstentions"] = sum(1 for _ in open(log)) if os.path.exists(log) else 0
    return _jsonable(d)


@app.get("/api/hardware")
def hardware():
    p = os.path.join(ROOT, "data", "tables", "hardware.csv")
    rows = pd.read_csv(p).fillna("").to_dict("records") if os.path.exists(p) else []
    return {"adapters": adapter_catalog(), "hardware_options": rows}


class IGTLTest(BaseModel):
    host: str = "127.0.0.1"
    port: int = 18944


@app.post("/api/hardware/test-igtl")
def test_igtl(req: IGTLTest):
    import ipaddress
    import socket
    try:
        ip = ipaddress.ip_address("127.0.0.1" if req.host == "localhost" else req.host)
    except ValueError:
        raise HTTPException(400, "give an IP address (loopback or private network only)")
    if not (ip.is_loopback or ip.is_private):
        raise HTTPException(400, "only loopback/private network addresses allowed")
    try:
        s = socket.create_connection((req.host, req.port), timeout=2); s.close()
        return {"reachable": True}
    except OSError as e:
        return {"reachable": False, "error": str(e)}


def main(host: str = "127.0.0.1", port: int = 8765):
    import uvicorn
    uvicorn.run(app, host=host, port=port, log_level="warning")


if __name__ == "__main__":
    main()
