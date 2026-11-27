"""Asynchronous real-time analysis pipeline with measured latency.

Producer: emits frames at the source frame rate (wall clock).
Consumer: analysis worker with a single-slot 'latest frame' buffer — if analysis
is slower than acquisition, stale frames are DROPPED (never queued), which keeps
latency bounded; drops are counted.

Measured per processed frame: queue wait, analysis time, end-to-end latency
(from frame due time to result available). Process memory (RSS) and CPU
utilisation are sampled. Numbers are only meaningful for the hardware they were
measured on.
"""
from __future__ import annotations

import os
import threading
import time
from dataclasses import dataclass, asdict, field
from typing import Callable, Dict, List, Optional

import numpy as np

from ..core.types import Frame


def rss_mb() -> float:
    try:
        with open("/proc/self/status") as fh:
            for line in fh:
                if line.startswith("VmRSS"):
                    return int(line.split()[1]) / 1024.0
    except OSError:
        pass
    import resource
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / (1024.0 * 1024.0) if os.uname().sysname == "Darwin" else r / 1024.0


@dataclass
class RealtimeReport:
    source_fps: float
    duration_s: float
    frames_emitted: int
    frames_processed: int
    frames_dropped: int
    processed_fps: float
    analysis_ms_p50: float
    analysis_ms_p95: float
    e2e_latency_ms_p50: float
    e2e_latency_ms_p95: float
    e2e_latency_ms_max: float
    rss_mb_start: float
    rss_mb_peak: float
    cpu_utilisation_cores: float
    per_stage_ms_mean: Dict[str, float] = field(default_factory=dict)
    hardware: Dict[str, str] = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)


def hardware_info() -> Dict[str, str]:
    import platform
    info = {"platform": platform.platform(), "machine": platform.machine(), "python": platform.python_version(),
            "logical_cpus": str(os.cpu_count())}
    try:
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                if line.startswith("model name"):
                    info["cpu_model"] = line.split(":", 1)[1].strip(); break
    except OSError:
        pass
    try:
        import torch
        info["torch"] = torch.__version__; info["torch_threads"] = str(torch.get_num_threads())
        info["mps_available"] = str(torch.backends.mps.is_available())
    except Exception:
        pass
    return info


def run_realtime(frames: List[Frame], analyze: Callable[[Frame], Dict], fps: float, duration_s: Optional[float] = None) -> RealtimeReport:
    """Replay ``frames`` (looping) at ``fps`` for ``duration_s`` with a concurrent analysis worker."""
    duration_s = duration_s or len(frames) / fps
    lock = threading.Lock()
    slot: Dict = {"frame": None, "due": None}
    stop = threading.Event()
    lat, ana, stages = [], [], {}
    counts = {"emitted": 0, "processed": 0, "dropped": 0}
    new_frame = threading.Event()

    def producer():
        t0 = time.perf_counter(); k = 0
        while not stop.is_set():
            due = t0 + k / fps
            now = time.perf_counter()
            if now < due:
                time.sleep(due - now)
            if time.perf_counter() - t0 > duration_s:
                break
            with lock:
                if slot["frame"] is not None:
                    counts["dropped"] += 1
                slot["frame"] = frames[k % len(frames)]; slot["due"] = due
            counts["emitted"] += 1
            new_frame.set()
            k += 1
        stop.set(); new_frame.set()

    def consumer():
        while True:
            new_frame.wait(0.5)
            with lock:
                f, due = slot["frame"], slot["due"]
                slot["frame"] = None
                new_frame.clear()
            if f is None:
                if stop.is_set():
                    break
                continue
            t1 = time.perf_counter()
            out = analyze(f)
            t2 = time.perf_counter()
            ana.append((t2 - t1) * 1000); lat.append((t2 - due) * 1000)
            for k, v in (out.get("timings") or {}).items():
                stages.setdefault(k, []).append(v)
            counts["processed"] += 1

    r0 = rss_mb(); peak = r0
    c0 = time.process_time(); w0 = time.perf_counter()
    th_p = threading.Thread(target=producer); th_c = threading.Thread(target=consumer)
    th_p.start(); th_c.start()
    while th_p.is_alive() or th_c.is_alive():
        peak = max(peak, rss_mb()); time.sleep(0.05)
        if not th_p.is_alive() and stop.is_set():
            th_c.join(timeout=5); break
    th_p.join(); th_c.join()
    wall = time.perf_counter() - w0
    cpu = (time.process_time() - c0) / wall
    pct = lambda v, q: float(np.percentile(v, q)) if v else float("nan")
    return RealtimeReport(fps, wall, counts["emitted"], counts["processed"], counts["dropped"], counts["processed"] / wall,
                          pct(ana, 50), pct(ana, 95), pct(lat, 50), pct(lat, 95), float(max(lat)) if lat else float("nan"),
                          r0, peak, cpu, {k: float(np.mean(v)) for k, v in stages.items()}, hardware_info())
