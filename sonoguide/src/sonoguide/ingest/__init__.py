"""Acquisition ingestion: files, DICOM, sequences, simulated-live replay, capture devices, OpenIGTLink."""
from __future__ import annotations

import json
import os
from typing import Optional

from .base import AcquisitionSource, InMemorySource
from .files import DicomSource, ImageSequenceSource, VideoFileSource, IMAGE_EXTS, VIDEO_EXTS
from .live import SimulatedLiveSource, CaptureDeviceSource, adapter_catalog


def open_source(uri: str, fps: Optional[float] = None) -> AcquisitionSource:
    """Open an acquisition source from a URI/path.

    Supported: video files, DICOM (.dcm or files with DICM preamble), single images,
    directories/globs of frames, ``capture:N`` (OS capture device),
    ``igtl://host:port`` (OpenIGTLink / PLUS). A ``<file>.json`` sidecar next to a
    video or image is applied as user-supplied metadata.
    """
    if uri.startswith("capture:"):
        return CaptureDeviceSource(int(uri.split(":", 1)[1]))
    if uri.startswith("igtl://"):
        from .igtl import OpenIGTLinkSource
        host, port = uri[len("igtl://"):].split(":")
        return OpenIGTLinkSource(host, int(port))
    sidecar = None
    sc = os.path.splitext(uri)[0] + ".json"
    if os.path.isfile(sc):
        with open(sc) as fh:
            sidecar = json.load(fh)
    low = uri.lower()
    if os.path.isfile(uri):
        if low.endswith(".dcm") or _is_dicom(uri):
            return DicomSource(uri)
        if low.endswith(VIDEO_EXTS):
            return VideoFileSource(uri, sidecar=sidecar)
        if low.endswith(IMAGE_EXTS):
            return ImageSequenceSource(uri, fps=fps, sidecar=sidecar)
    return ImageSequenceSource(uri, fps=fps, sidecar=sidecar)


def _is_dicom(path: str) -> bool:
    try:
        with open(path, "rb") as fh:
            fh.seek(128)
            return fh.read(4) == b"DICM"
    except OSError:
        return False
