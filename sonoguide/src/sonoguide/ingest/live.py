"""Live and simulated-live sources, plus the device-SDK adapter interface.

* ``SimulatedLiveSource`` replays any recorded source at acquisition speed with a
  realistic drop-oldest policy — what a slow analysis pipeline would experience
  when attached to a probe streaming at a fixed frame rate.
* ``CaptureDeviceSource`` reads from an OS video-capture device (e.g. a USB/HDMI
  frame grabber attached to a cart ultrasound system's permitted video output).
* ``DeviceSDKAdapter`` defines what a manufacturer integration must provide.
  No proprietary SDK is bundled. Adapters are only implemented where the vendor's
  licence permits; see docs/hardware_integration_spec.md.
"""
from __future__ import annotations

import abc
import time
from typing import Dict, Iterator, List, Optional

import cv2

from ..core.types import AcquisitionMode, Frame, MetaField, to_gray_uint8
from .base import AcquisitionSource


class SimulatedLiveSource(AcquisitionSource):
    """Wrap a recorded source and emit frames on a wall-clock schedule.

    ``consumer_busy_until`` semantics: the generator yields the newest frame that
    is due when the consumer asks; frames that became due while the consumer was
    busy are counted as dropped (as with a real-time stream and a single-slot buffer).
    """
    mode = AcquisitionMode.LIVE  # behaves like live, but data are recorded — flagged below

    def __init__(self, inner: AcquisitionSource, fps: Optional[float] = None, realtime: bool = True, loop: bool = False):
        super().__init__()
        self.inner = inner
        self.metadata = inner.metadata
        self.name = f"simulated-live({inner.name})"
        fr = fps or inner.metadata.frame_rate.value or 30.0
        self.fps = float(fr)
        self.realtime = realtime
        self.loop = loop
        self.dropped = 0
        self.emitted = 0
        self.metadata.extra["replay"] = MetaField.known(
            {"simulated_live": True, "fps": self.fps}, "SimulatedLiveSource (recorded data replayed at acquisition speed)")

    def __len__(self):
        return len(self.inner)

    def frames(self) -> Iterator[Frame]:
        frames: List[Frame] = list(self.inner.frames())
        n = len(frames)
        if n == 0:
            return
        t0 = time.perf_counter()
        last = -1
        while True:
            if self.realtime:
                due = int((time.perf_counter() - t0) * self.fps)
            else:
                due = last + 1
            if not self.loop and due >= n:
                if last < n - 1:
                    self.dropped += max(0, n - 1 - last - 1)
                    yield frames[n - 1]
                    self.emitted += 1
                return
            if due > last:
                self.dropped += max(0, due - last - 1)
                last = due
                f = frames[due % n]
                self.emitted += 1
                yield f
            else:
                time.sleep(max(0.0, (last + 1) / self.fps - (time.perf_counter() - t0)))


class CaptureDeviceSource(AcquisitionSource):
    """OS capture device via OpenCV (frame grabber or webcam).

    Only device-reported frame size/fps are KNOWN; depth, probe and settings are
    UNAVAILABLE because a video signal does not carry them (on-screen text could
    be OCR'd in future — that would be ESTIMATED).
    """
    mode = AcquisitionMode.LIVE

    def __init__(self, device_index: int = 0, max_frames: Optional[int] = None):
        super().__init__()
        self.device_index = device_index
        self.max_frames = max_frames
        self.name = f"capture:{device_index}"
        self.cap = None
        for k in ("imaging_depth", "probe_type", "device_model", "acquisition_settings", "pose_tracking"):
            setattr(self.metadata, k, MetaField.unavailable("not present in a video signal"))

    def open(self):
        self.cap = cv2.VideoCapture(self.device_index)
        if not self.cap.isOpened():
            raise IOError(f"capture device {self.device_index} not available")
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.metadata.frame_rate = MetaField.known(fps, "capture driver", "Hz") if fps > 0 else MetaField.unavailable("driver reports none")
        return self

    def close(self):
        if self.cap is not None:
            self.cap.release()

    def frames(self) -> Iterator[Frame]:
        if self.cap is None:
            self.open()
        i = 0
        while self.max_frames is None or i < self.max_frames:
            ok, img = self.cap.read()
            if not ok:
                break
            yield Frame(i, MetaField.known(time.time(), "host clock at capture (includes grabber latency)", "s"),
                        to_gray_uint8(img[..., ::-1]))
            i += 1


class DeviceSDKAdapter(AcquisitionSource, abc.ABC):
    """Interface every manufacturer-SDK integration must implement.

    Required capabilities are declared up front so the UI can show what an
    integration can and cannot provide *before* connecting.
    """
    mode = AcquisitionMode.LIVE
    vendor: str = "unknown"
    capabilities: Dict[str, str] = {}
    status: str = "not implemented"

    @abc.abstractmethod
    def connect(self, **kwargs) -> None: ...

    @abc.abstractmethod
    def set_imaging_parameters(self, depth_mm: Optional[float] = None, gain_db: Optional[float] = None) -> None: ...


class _PlannedAdapter(DeviceSDKAdapter):
    def connect(self, **kwargs):
        raise NotImplementedError(f"{self.vendor} adapter: {self.status}")

    def set_imaging_parameters(self, depth_mm=None, gain_db=None):
        raise NotImplementedError

    def frames(self):
        raise NotImplementedError(f"{self.vendor} adapter: {self.status}")


class ClariusCastAdapter(_PlannedAdapter):
    vendor = "Clarius"
    status = ("planned — requires Clarius Cast API binaries/licence from clariusdev; not bundled. "
              "Verify current licence and supported OS before implementation.")
    capabilities = {"image": "scan-converted B-mode via Cast API (per vendor docs)", "pose": "IMU per vendor docs (unverified here)",
                    "raw": "separate research access (per vendor docs)"}


class OpenIGTLinkAdapterInfo(_PlannedAdapter):
    vendor = "PLUS Toolkit / OpenIGTLink"
    status = "implemented as sonoguide.ingest.igtl.OpenIGTLinkSource"
    capabilities = {"image": "IMAGE messages", "pose": "TRANSFORM messages from optical/EM tracker", "raw": "depends on PLUS device"}


class FrameGrabberAdapterInfo(_PlannedAdapter):
    vendor = "Generic HDMI/DVI frame grabber"
    status = "implemented as sonoguide.ingest.live.CaptureDeviceSource"
    capabilities = {"image": "screen video (includes UI overlays)", "pose": "none", "raw": "none"}


ADAPTERS = [OpenIGTLinkAdapterInfo, FrameGrabberAdapterInfo, ClariusCastAdapter]


def adapter_catalog() -> List[Dict]:
    return [{"vendor": a.vendor, "status": a.status, "capabilities": a.capabilities} for a in ADAPTERS]
