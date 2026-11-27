"""File-based acquisition sources: video files, single images, image sequences, DICOM."""
from __future__ import annotations

import glob
import os
import re
from typing import Iterator, List, Optional

import cv2
import numpy as np

from ..core.types import AcquisitionMode, Frame, MetaField, to_gray_uint8
from .base import AcquisitionSource

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")
VIDEO_EXTS = (".mp4", ".avi", ".mov", ".mkv", ".m4v", ".wmv", ".mpg", ".mpeg")


class VideoFileSource(AcquisitionSource):
    """Prerecorded ultrasound video (screen recordings, exported cine loops).

    Timestamps come from the container (CAP_PROP_POS_MSEC) when the decoder reports
    them; otherwise they are ESTIMATED from the nominal frame rate. Imaging depth,
    probe and device are UNAVAILABLE for plain video unless supplied by a sidecar.
    """
    mode = AcquisitionMode.RECORDED

    def __init__(self, path: str, sidecar: Optional[dict] = None) -> None:
        super().__init__()
        self.path = path
        self.name = os.path.basename(path)
        cap = cv2.VideoCapture(path)
        if not cap.isOpened():
            raise IOError(f"cannot open video {path}")
        fps = cap.get(cv2.CAP_PROP_FPS)
        self._n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self._w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self._h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()
        if fps and fps > 0:
            self.metadata.frame_rate = MetaField.known(float(fps), "video container header", "Hz")
        else:
            self.metadata.frame_rate = MetaField.unavailable("container reports no fps")
        for k in ("imaging_depth", "probe_type", "device_model", "orientation", "pose_tracking"):
            setattr(self.metadata, k, MetaField.unavailable("not encoded in plain video"))
        if sidecar:
            apply_sidecar(self.metadata, sidecar)

    def __len__(self):
        return self._n

    def frames(self) -> Iterator[Frame]:
        cap = cv2.VideoCapture(self.path)
        fps = self.metadata.frame_rate.value
        i = 0
        try:
            while True:
                ok, img = cap.read()
                if not ok:
                    break
                ms = cap.get(cv2.CAP_PROP_POS_MSEC)
                if ms and ms > 0 or (i == 0 and ms == 0):
                    ts = MetaField.known(ms / 1000.0, "decoder presentation timestamp", "s")
                elif fps:
                    ts = MetaField.estimated(i / fps, "index / container fps", "s")
                else:
                    ts = MetaField.unavailable("no timing")
                yield Frame(index=i, timestamp_s=ts, image=to_gray_uint8(img[..., ::-1]))
                i += 1
        finally:
            cap.release()

    def get_frame(self, index: int) -> Frame:
        cap = cv2.VideoCapture(self.path)
        cap.set(cv2.CAP_PROP_POS_FRAMES, index)
        ok, img = cap.read()
        ms = cap.get(cv2.CAP_PROP_POS_MSEC)
        cap.release()
        if not ok:
            raise IndexError(index)
        return Frame(index=index, timestamp_s=MetaField.known(ms / 1000.0, "decoder", "s"),
                     image=to_gray_uint8(img[..., ::-1]))


class ImageSequenceSource(AcquisitionSource):
    """A single image or a directory/glob of frames (sorted naturally)."""
    mode = AcquisitionMode.RECORDED

    def __init__(self, path_or_glob: str, fps: Optional[float] = None, sidecar: Optional[dict] = None):
        super().__init__()
        if os.path.isdir(path_or_glob):
            files = [f for f in glob.glob(os.path.join(path_or_glob, "*")) if f.lower().endswith(IMAGE_EXTS)]
        elif any(c in path_or_glob for c in "*?["):
            files = glob.glob(path_or_glob)
        else:
            files = [path_or_glob]
        self.files = sorted(files, key=_natural_key)
        if not self.files:
            raise FileNotFoundError(path_or_glob)
        self.name = os.path.basename(path_or_glob.rstrip("/")) or path_or_glob
        if fps:
            self.metadata.frame_rate = MetaField.known(float(fps), "user supplied", "Hz")
        else:
            self.metadata.frame_rate = MetaField.unavailable("still images carry no timing")
        if sidecar:
            apply_sidecar(self.metadata, sidecar)

    def __len__(self):
        return len(self.files)

    def _load(self, i: int) -> np.ndarray:
        img = cv2.imread(self.files[i], cv2.IMREAD_UNCHANGED)
        if img is None:
            raise IOError(self.files[i])
        if img.ndim == 3:
            img = img[..., ::-1]
        return to_gray_uint8(img)

    def frames(self) -> Iterator[Frame]:
        for i in range(len(self.files)):
            yield self.get_frame(i)

    def get_frame(self, index: int) -> Frame:
        fps = self.metadata.frame_rate.value
        ts = MetaField.estimated(index / fps, "index / supplied fps", "s") if fps else MetaField.unavailable("still image")
        return Frame(index=index, timestamp_s=ts, image=self._load(index),
                     labels={"file": os.path.basename(self.files[index])})


class DicomSource(AcquisitionSource):
    """Single- or multi-frame ultrasound DICOM (US Image Storage / US Multi-frame).

    Reads physical calibration from the Sequence of Ultrasound Regions
    (0018,6011) when present (PhysicalDeltaX/Y in cm → mm). Frame timing from
    FrameTime (0018,1063) or FrameTimeVector (0018,1065). Compressed transfer
    syntaxes require the corresponding pydicom pixel handlers to be installed.
    """
    mode = AcquisitionMode.RECORDED

    def __init__(self, path: str) -> None:
        super().__init__()
        import pydicom
        self.path = path
        self.name = os.path.basename(path)
        self.ds = pydicom.dcmread(path)
        ds = self.ds
        arr = ds.pixel_array
        nframes = int(getattr(ds, "NumberOfFrames", 1) or 1)
        if nframes == 1:
            arr = arr[None]
        spp = int(getattr(ds, "SamplesPerPixel", 1))
        if spp == 3 and getattr(ds, "PhotometricInterpretation", "").startswith("YBR"):
            from pydicom.pixels import convert_color_space
            arr = convert_color_space(arr, ds.PhotometricInterpretation, "RGB")
        self.array = arr
        md = self.metadata
        md.manufacturer = _dcm_field(ds, "Manufacturer", "(0008,0070)")
        md.device_model = _dcm_field(ds, "ManufacturerModelName", "(0008,1090)")
        md.probe_type = _dcm_field(ds, "TransducerData", "(0018,5010)")
        md.subject_id = MetaField.unavailable("patient identifiers are intentionally not read")
        ft = getattr(ds, "FrameTime", None)
        ftv = getattr(ds, "FrameTimeVector", None)
        self._times = None
        if ftv is not None and not isinstance(ftv, (int, float)) and len(ftv) == nframes and nframes > 1:
            self._times = np.cumsum(np.asarray(ftv, float)) / 1000.0
            md.frame_rate = MetaField.estimated(float(1000.0 / np.mean(np.asarray(ftv, float)[1:])) if nframes > 1 else None,
                                                "mean of FrameTimeVector (0018,1065)", "Hz")
        elif ft:
            md.frame_rate = MetaField.known(1000.0 / float(ft), "FrameTime (0018,1063)", "Hz")
        elif getattr(ds, "CineRate", None):
            md.frame_rate = MetaField.known(float(ds.CineRate), "CineRate (0018,0040)", "Hz")
        else:
            md.frame_rate = MetaField.unavailable("no timing tags")
        regions = getattr(ds, "SequenceOfUltrasoundRegions", None)
        if regions:
            # choose the 2-D tissue region (RegionSpatialFormat 1) with the largest area
            def _area(rr):
                try:
                    return (int(rr.RegionLocationMaxX1) - int(rr.RegionLocationMinX0)) * (int(rr.RegionLocationMaxY1) - int(rr.RegionLocationMinY0))
                except AttributeError:
                    return 0
            two_d = [rr for rr in regions if int(getattr(rr, "RegionSpatialFormat", 1)) == 1] or list(regions)
            r = max(two_d, key=_area)
            dx, dy = getattr(r, "PhysicalDeltaX", None), getattr(r, "PhysicalDeltaY", None)
            ux, uy = getattr(r, "PhysicalUnitsXDirection", None), getattr(r, "PhysicalUnitsYDirection", None)
            if dx and dy and ux == 3 and uy == 3:  # 3 == cm
                md.pixel_spacing = MetaField.known((abs(float(dy)) * 10.0, abs(float(dx)) * 10.0),
                                                   "SequenceOfUltrasoundRegions PhysicalDelta (cm→mm)", "mm/px")
                y0, y1 = getattr(r, "RegionLocationMinY0", None), getattr(r, "RegionLocationMaxY1", None)
                if y0 is not None and y1 is not None:
                    md.imaging_depth = MetaField.estimated((int(y1) - int(y0)) * abs(float(dy)) * 10.0,
                                                           "region height × PhysicalDeltaY", "mm")
            md.extra["region_spatial_format"] = MetaField.known(int(getattr(r, "RegionSpatialFormat", 0)),
                                                                "RegionSpatialFormat (0018,6012)")
        if md.imaging_depth.provenance.value == "unavailable":
            md.imaging_depth = MetaField.unavailable("no ultrasound region calibration")
        md.pose_tracking = MetaField.unavailable("standard US DICOM carries no probe pose")
        settings = {}
        for tag in ("TransducerFrequency", "DepthOfScanField", "MechanicalIndex", "BoneThermalIndex",
                    "SoftTissueThermalIndex", "ProcessingFunction"):
            v = getattr(ds, tag, None)
            if v is not None:
                settings[tag] = str(v)
        md.acquisition_settings = MetaField.known(settings, "DICOM acquisition tags") if settings else \
            MetaField.unavailable("no acquisition-setting tags")

    def __len__(self):
        return int(self.array.shape[0])

    def get_frame(self, index: int) -> Frame:
        if self._times is not None:
            ts = MetaField.known(float(self._times[index]), "FrameTimeVector", "s")
        elif self.metadata.frame_rate.value:
            ts = MetaField.known(index / self.metadata.frame_rate.value, "FrameTime × index", "s")
        else:
            ts = MetaField.unavailable("no timing")
        return Frame(index=index, timestamp_s=ts, image=to_gray_uint8(self.array[index]))

    def frames(self) -> Iterator[Frame]:
        for i in range(len(self)):
            yield self.get_frame(i)


def _dcm_field(ds, attr: str, tag: str) -> MetaField:
    v = getattr(ds, attr, None)
    if v in (None, ""):
        return MetaField.unavailable(f"{attr} {tag} absent")
    return MetaField.known(str(v), f"DICOM {attr} {tag}")


def apply_sidecar(md, sidecar: dict) -> None:
    """Apply user-supplied metadata (e.g. JSON next to a video). Marked KNOWN with source 'sidecar'."""
    units = {"imaging_depth": "mm", "frame_rate": "Hz", "pixel_spacing": "mm/px"}
    for k, v in sidecar.items():
        if k == "pixel_spacing" and not isinstance(v, (list, tuple)):
            v = (float(v), float(v))   # scalar → isotropic (row, col)
        if hasattr(md, k) and k != "extra":
            setattr(md, k, MetaField.known(v, "user sidecar metadata", units.get(k, "")))
        else:
            md.extra[k] = MetaField.known(v, "user sidecar metadata")


def _natural_key(s: str) -> List:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]
