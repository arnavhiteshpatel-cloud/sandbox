"""Acquisition-source abstraction (the hardware abstraction layer's lowest level).

Every input — a recorded video, a DICOM cine, a folder of frames, the simulator,
a frame grabber, or a future manufacturer SDK — is exposed as an
``AcquisitionSource``. Downstream analysis only ever sees ``Frame`` objects and
``AcquisitionMetadata`` with explicit provenance.
"""
from __future__ import annotations

import abc
from typing import Dict, Iterator, List, Optional

import numpy as np

from ..core.types import AcquisitionMetadata, AcquisitionMode, Frame, MetaField


class AcquisitionSource(abc.ABC):
    mode: AcquisitionMode = AcquisitionMode.RECORDED
    name: str = "source"

    def __init__(self) -> None:
        self.metadata = AcquisitionMetadata()

    # -- lifecycle -----------------------------------------------------------------
    def open(self) -> "AcquisitionSource":
        return self

    def close(self) -> None:
        pass

    def __enter__(self):
        return self.open()

    def __exit__(self, *exc):
        self.close()

    # -- access --------------------------------------------------------------------
    @abc.abstractmethod
    def frames(self) -> Iterator[Frame]:
        """Yield frames in acquisition order."""

    def __len__(self) -> int:  # may be unknown for live sources
        raise TypeError(f"{type(self).__name__} has no known length")

    def get_frame(self, index: int) -> Frame:
        for f in self.frames():
            if f.index == index:
                return f
        raise IndexError(index)

    def describe(self) -> Dict:
        try:
            n = len(self)
        except TypeError:
            n = None
        return {"name": self.name, "type": type(self).__name__, "mode": self.mode.value,
                "n_frames": n, "metadata": self.metadata.to_dict()}


class InMemorySource(AcquisitionSource):
    """A list of frames held in memory (used for tests, dataset clips and the simulator)."""

    def __init__(self, images: List[np.ndarray], fps: Optional[float] = None,
                 name: str = "memory", mode: AcquisitionMode = AcquisitionMode.RECORDED,
                 fps_source: str = "caller supplied", poses=None, labels=None) -> None:
        super().__init__()
        from ..core.types import to_gray_uint8
        self.images = [to_gray_uint8(i) for i in images]
        self.name = name
        self.mode = mode
        self.poses = poses
        self.labels = labels
        if fps:
            self.metadata.frame_rate = MetaField.known(float(fps), fps_source, "Hz")
        else:
            self.metadata.frame_rate = MetaField.unavailable("no frame rate supplied")

    def __len__(self):
        return len(self.images)

    def frames(self) -> Iterator[Frame]:
        fps = self.metadata.frame_rate.value
        for i, im in enumerate(self.images):
            ts = MetaField.estimated(i / fps, "index / nominal frame rate", "s") if fps else MetaField.unavailable("no timing")
            pose = self.poses[i] if self.poses is not None else None
            lab = self.labels[i] if self.labels is not None else {}
            yield Frame(index=i, timestamp_s=ts, image=im, pose=pose, labels=lab)

    def get_frame(self, index: int) -> Frame:
        fps = self.metadata.frame_rate.value
        ts = MetaField.estimated(index / fps, "index / nominal frame rate", "s") if fps else MetaField.unavailable("no timing")
        return Frame(index=index, timestamp_s=ts, image=self.images[index],
                     pose=self.poses[index] if self.poses is not None else None,
                     labels=self.labels[index] if self.labels is not None else {})
