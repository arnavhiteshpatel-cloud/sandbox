"""Physics-inspired B-mode renderer (ray-based, NOT a wave/acoustic solver).

Per scan line of a curvilinear transducer, along depth:
  * Specular reflection at impedance boundaries: amplitude coefficient
    r = (Z2 − Z1)/(Z2 + Z1); skull echoes are weighted by beam incidence angle
    (lateral skull walls appear weaker — the familiar 'drop-out').
  * Transmission loss across interfaces: two-way *amplitude* factor t12·t21 = (1 − r²).
  * Frequency-dependent attenuation: α [dB/cm/MHz] × f × 2·path.
  * Diffuse scattering × fully-developed speckle: a complex Gaussian random field
    fixed to the anatomy (so speckle moves coherently with probe motion), blurred
    by an axial/lateral PSF whose lateral width grows with depth; envelope = |·|.
  * Reverberation: attenuated copies of strong near-field echoes at 2× and 3× depth.
  * Electronic noise floor, auto-TGC (assumes 0.25 dB/cm/MHz: the beam path is largely
    low-attenuation amniotic fluid), gain, 60 dB log compression, scan conversion.
Consequences that emerge (rather than being painted): acoustic shadowing behind
bone (spine, skull), enhancement behind fluid (amniotic fluid has ~no attenuation
while TGC assumes some), and depth-dependent resolution.

Not modelled: diffraction, refraction/aberration, side lobes, harmonic imaging,
speed-of-sound errors, tissue deformation, probe pressure, motion blur.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from functools import lru_cache
from typing import Dict, Optional, Tuple

import cv2
import numpy as np
from scipy import ndimage as ndi

from .phantom import Phantom, SID, TISSUE_ID
from .probe import ProbePose


@dataclass(frozen=True)
class ProbeGeometry:
    radius_mm: float = 45.0          # curvilinear probe radius
    fov_deg: float = 70.0
    depth_mm: float = 130.0
    n_lines: int = 128
    n_samples: int = 300
    freq_mhz: float = 3.5
    out_size: int = 160              # scan-converted image is out_size × out_size


@dataclass
class ImagingSettings:
    gain_db: float = 0.0
    dynamic_range_db: float = 60.0
    tgc_db_per_cm: Optional[float] = None   # two-way TGC slope in dB/cm; None = auto (0.25 dB/cm/MHz × 2 × f)
    noise_level: float = 0.0012
    reverb: float = 0.22
    speckle: bool = True


@dataclass
class RenderResult:
    image: np.ndarray            # uint8 (S, S) scan-converted B-mode
    structures: np.ndarray       # int16 (S, S) ground-truth structure id (-1 outside FOV)
    fov_mask: np.ndarray         # bool (S, S)
    polar_structures: np.ndarray # (n_lines, n_samples)
    mm_per_px: float


_NOISE_N = 128   # 128 × 0.6 mm = 76.8 mm period (> fetal head size)
DIFFUSE_LEVEL = 0.06   # diffuse scatter relative to a strong specular echo (≈ −30 dB for soft tissue)
TGC_AUTO = 0.25        # dB/cm/MHz assumed by auto-TGC (path is largely low-attenuation fluid)
_NOISE_SPACING = 0.6  # mm


@lru_cache(maxsize=8)
def _noise_grid(seed: int) -> Tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    return (rng.standard_normal((_NOISE_N,) * 3).astype(np.float32),
            rng.standard_normal((_NOISE_N,) * 3).astype(np.float32))


def _sample_noise(Q: np.ndarray, seed: int) -> np.ndarray:
    gr, gi = _noise_grid(seed)
    c = (Q / _NOISE_SPACING).T
    re = ndi.map_coordinates(gr, c, order=1, mode="grid-wrap")
    im = ndi.map_coordinates(gi, c, order=1, mode="grid-wrap")
    return re + 1j * im


@lru_cache(maxsize=8)
def _scan_conversion(g: ProbeGeometry):
    """Return (map_x, map_y, fov_mask, mm_per_px) mapping the output image to (line, sample) indices."""
    half = np.deg2rad(g.fov_deg / 2)
    r0, r1 = g.radius_mm, g.radius_mm + g.depth_mm
    width = 2 * r1 * np.sin(half)
    height = r1 - r0 * np.cos(half)
    span = max(width, height)
    S = g.out_size
    mmpp = span / S
    xs = (np.arange(S) + 0.5) * mmpp - span / 2
    zs = (np.arange(S) + 0.5) * mmpp + r0 * np.cos(half) - (span - height) / 2
    X, Zz = np.meshgrid(xs, zs)
    r = np.hypot(X, Zz)
    th = np.arctan2(X, Zz)
    li = (th + half) / (2 * half) * (g.n_lines - 1)
    si = (r - r0) / (r1 - r0) * (g.n_samples - 1)
    mask = (th >= -half) & (th <= half) & (r >= r0) & (r <= r1)
    return si.astype(np.float32), li.astype(np.float32), mask, float(mmpp)


def scan_points(g: ProbeGeometry) -> Tuple[np.ndarray, np.ndarray]:
    """Sample positions in the probe frame (n_lines·n_samples, 3) and the per-sample depth (mm)."""
    half = np.deg2rad(g.fov_deg / 2)
    th = np.linspace(-half, half, g.n_lines)
    rr = np.linspace(g.radius_mm, g.radius_mm + g.depth_mm, g.n_samples)
    TH, RR = np.meshgrid(th, rr, indexing="ij")
    pu = RR * np.sin(TH)
    pv = RR * np.cos(TH) - g.radius_mm
    P = np.stack([pu, np.zeros_like(pu), pv], axis=-1).reshape(-1, 3)
    return P, (RR - g.radius_mm)


class Renderer:
    def __init__(self, geometry: ProbeGeometry = ProbeGeometry(), settings: ImagingSettings = ImagingSettings()):
        self.g = geometry
        self.s = settings
        self._P, self._depth = scan_points(geometry)

    def probe_points_world(self, pose: ProbePose) -> np.ndarray:
        return pose.t + self._P @ pose.R.T

    def render(self, phantom: Phantom, pose: ProbePose, seed_offset: int = 0) -> RenderResult:
        g, s = self.g, self.s
        L, N = g.n_lines, g.n_samples
        Pw = self.probe_points_world(pose)
        struct, tissue = phantom.labels(Pw)
        struct = struct.reshape(L, N); tissue = tissue.reshape(L, N)
        Z = phantom.Z[tissue]
        scat = phantom.scatter[tissue]
        att = phantom.atten[tissue]
        dr_cm = (g.depth_mm / (N - 1)) / 10.0
        # interface reflection coefficients between consecutive samples
        Zprev = np.concatenate([Z[:, :1], Z[:, :-1]], axis=1)
        r = (Z - Zprev) / (Z + Zprev)
        # incidence weighting for skull boundaries
        R = pose.R
        beam_dirs = (self._P + np.array([0, 0, g.radius_mm]))
        beam_dirs = beam_dirs / np.linalg.norm(beam_dirs, axis=1, keepdims=True)
        beam_w = beam_dirs @ R.T
        skull_edge = (np.abs(r) > 0.05).reshape(-1) & np.isin(tissue.reshape(-1), [TISSUE_ID["skull"], TISSUE_ID["brain"], TISSUE_ID["spine"]])
        inc = np.ones(L * N)
        if skull_edge.any():
            Q = phantom.to_head(Pw[skull_edge])
            nrm_h = phantom.skull_normal_head(Q)
            nrm_w = nrm_h @ phantom.subject.R_head.T
            inc[skull_edge] = 0.15 + 0.85 * np.abs(np.sum(nrm_w * beam_w[skull_edge], axis=1)) ** 2
        spec = np.abs(r) * inc.reshape(L, N)
        # two-way transmission & attenuation (cumulative along depth)
        trans_if = 1 - r ** 2   # two-way amplitude transmission t12·t21
        att_db = 2.0 * att * g.freq_mhz * dr_cm
        log_T = np.cumsum(np.log(np.clip(trans_if, 1e-6, 1)) - att_db * np.log(10) / 20.0, axis=1)
        T = np.exp(log_T)
        # speckle
        if s.speckle:
            seed = (phantom.subject.seed * 7919 + seed_offset) % (2 ** 31)
            Qh = phantom.to_head(Pw) + phantom.subject.speckle_offset
            fetal = np.isin(struct.reshape(-1), [SID[k] for k in SID if k not in ("background", "abdominal_wall", "uterine_wall", "amniotic_fluid")])
            Qn = np.where(fetal[:, None], Qh, Pw + 500.0)
            cn = _sample_noise(Qn, seed).reshape(L, N)
            sig_ax = 0.9
            sig_lat = np.clip(0.6 + 1.6 * (np.arange(N) / N), 0.6, 2.2)
            cr = ndi.gaussian_filter1d(cn.real, sig_ax, axis=1); ci = ndi.gaussian_filter1d(cn.imag, sig_ax, axis=1)
            # depth-dependent lateral blur: blend two blurs
            cr1 = ndi.gaussian_filter1d(cr, 0.6, axis=0); ci1 = ndi.gaussian_filter1d(ci, 0.6, axis=0)
            cr2 = ndi.gaussian_filter1d(cr, 2.2, axis=0); ci2 = ndi.gaussian_filter1d(ci, 2.2, axis=0)
            w = (sig_lat - 0.6) / 1.6
            env = np.abs((cr1 * (1 - w) + cr2 * w) + 1j * (ci1 * (1 - w) + ci2 * w))
            env /= (np.mean(env) + 1e-9)
        else:
            env = np.ones((L, N))
        # specular echoes get a short axial blur
        spec_b = ndi.gaussian_filter1d(spec, 0.8, axis=1) * 3.0
        echo = T * (scat * env * DIFFUSE_LEVEL + spec_b)
        # reverberation from near-field strong echoes
        if s.reverb > 0:
            near = echo.copy()
            near[:, int(N * 0.2):] = 0
            rev = np.zeros_like(echo)
            for k, a in ((2, s.reverb), (3, s.reverb * 0.35)):
                idx = np.arange(N) // k
                rev += a * near[:, idx] * (idx < int(N * 0.2))
            echo = echo + rev * T.mean(axis=1, keepdims=True) ** 0  # reverberation not shadowed (heuristic)
        slope = TGC_AUTO * 2 * g.freq_mhz if s.tgc_db_per_cm is None else s.tgc_db_per_cm   # dB per cm depth (two-way)
        tgc = slope * (self._depth.reshape(L, N) / 10.0)
        echo = echo * 10 ** ((tgc + s.gain_db) / 20.0)
        # electronic noise floor (added after TGC: approximates a display-referred noise floor)
        rng = np.random.default_rng((phantom.subject.seed * 31 + seed_offset + 17) % (2 ** 31))
        echo = echo + np.abs(rng.normal(0, s.noise_level, echo.shape)) * 10 ** (s.gain_db / 20.0)
        db = 20 * np.log10(echo + 1e-9)
        ref = 0.0  # 0 dB ≈ strong specular echo
        img_p = np.clip((db - ref + s.dynamic_range_db) / s.dynamic_range_db, 0, 1)
        # scan conversion
        map_s, map_l, mask, mmpp = _scan_conversion(g)
        img = cv2.remap((img_p * 255).astype(np.float32), map_s, map_l, cv2.INTER_LINEAR, borderValue=0)
        img = np.where(mask, img, 0).astype(np.uint8)
        st = cv2.remap(struct.astype(np.float32), map_s, map_l, cv2.INTER_NEAREST, borderValue=-1).astype(np.int16)
        st[~mask] = -1
        return RenderResult(img, st, mask, struct, mmpp)


def domain_shifted(settings: ImagingSettings, rng: np.random.Generator) -> ImagingSettings:
    """Random imaging-setting perturbation used for TRAINING-time domain randomisation."""
    return replace(settings, gain_db=float(rng.uniform(-8, 8)), dynamic_range_db=float(rng.uniform(48, 72)),
                   noise_level=float(rng.uniform(0.0006, 0.006)), reverb=float(rng.uniform(0.05, 0.45)))


def out_of_range_imaging(settings: ImagingSettings, rng: np.random.Generator) -> ImagingSettings:
    """Imaging settings OUTSIDE the training randomisation ranges (used only for testing):
    |gain| 9–13 dB, dynamic range 40–46 or 74–80 dB, noise 2–3× the training maximum,
    strong reverberation 0.5–0.7."""
    return replace(settings, gain_db=float(rng.choice([-1, 1]) * rng.uniform(9, 13)),
                   dynamic_range_db=float(rng.choice([rng.uniform(40, 46), rng.uniform(74, 80)])),
                   noise_level=float(rng.uniform(0.012, 0.018)), reverb=float(rng.uniform(0.5, 0.7)))
