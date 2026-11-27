"""Minimal OpenIGTLink (protocol v1/v2 header) IMAGE + TRANSFORM client/encoder.

Why this exists: OpenIGTLink is the open, documented protocol used by the PLUS
Toolkit and 3D Slicer/SlicerIGT. PLUS can acquire from several research
ultrasound systems and frame grabbers together with optical/EM trackers and
re-broadcast synchronised *image + probe pose* over OpenIGTLink. Supporting this
protocol therefore gives SonoGuide a vendor-neutral path to tracked live data
without any proprietary SDK. (Which devices PLUS supports is documented by the
PLUS project; nothing here claims support for any particular probe.)

Implemented: 58-byte header, CRC-64 (ECMA-182), IMAGE (uint8/uint16/int16/float32
scalar types, 1 component) and TRANSFORM bodies. Not implemented: extended
headers/metadata of v3, compressed/video messages, STRING/STATUS handling.
"""
from __future__ import annotations

import socket
import struct
import time
from dataclasses import dataclass
from typing import Iterator, Optional, Tuple

import numpy as np

from ..core.types import AcquisitionMode, Frame, MetaField, Pose, Provenance, to_gray_uint8
from .base import AcquisitionSource

HEADER_FMT = ">H12s20sQQQ"
HEADER_SIZE = struct.calcsize(HEADER_FMT)  # 58
_POLY = 0x42F0E1EBA9EA3693
_SCALAR = {2: np.int8, 3: np.uint8, 4: np.int16, 5: np.uint16, 6: np.int32, 7: np.uint32, 10: np.float32, 11: np.float64}
_SCALAR_INV = {np.dtype(v): k for k, v in _SCALAR.items()}


def _make_table():
    tbl = []
    for i in range(256):
        crc = i << 56
        for _ in range(8):
            crc = ((crc << 1) ^ _POLY) if crc & (1 << 63) else (crc << 1)
            crc &= 0xFFFFFFFFFFFFFFFF
        tbl.append(crc)
    return tbl


_TABLE = _make_table()


def crc64(data: bytes) -> int:
    crc = 0
    for b in data:
        crc = _TABLE[((crc >> 56) ^ b) & 0xFF] ^ ((crc << 8) & 0xFFFFFFFFFFFFFFFF)
    return crc


def _ts_to_igtl(t: float) -> int:
    sec = int(t)
    frac = int((t - sec) * (1 << 32)) & 0xFFFFFFFF
    return (sec << 32) | frac


def _igtl_to_ts(v: int) -> float:
    return (v >> 32) + (v & 0xFFFFFFFF) / float(1 << 32)


@dataclass
class IGTLMessage:
    type: str
    device: str
    timestamp: float
    body: bytes
    crc_ok: bool


def encode_message(msg_type: str, device: str, body: bytes, timestamp: Optional[float] = None, version: int = 1) -> bytes:
    ts = _ts_to_igtl(time.time() if timestamp is None else timestamp)
    hdr = struct.pack(HEADER_FMT, version, msg_type.encode()[:12].ljust(12, b"\0"),
                      device.encode()[:20].ljust(20, b"\0"), ts, len(body), crc64(body))
    return hdr + body


def encode_image(img: np.ndarray, spacing_mm=(1.0, 1.0, 1.0), device="Image_Reference",
                 timestamp=None, origin_mm=(0.0, 0.0, 0.0)) -> bytes:
    a = np.ascontiguousarray(img)
    if a.ndim == 2:
        a = a[None]  # (z, y, x)
    nz, ny, nx = a.shape
    st = _SCALAR_INV[np.dtype(a.dtype.type)]
    sx, sy, sz = spacing_mm
    t = (sx, 0.0, 0.0); s = (0.0, sy, 0.0); n = (0.0, 0.0, sz)
    hdr = struct.pack(">HBBBB3H12f3H3H", 1, 1, st, 1, 1,   # endian flag 1 = big: data are always written big-endian
                      nx, ny, nz, *t, *s, *n, *origin_mm, 0, 0, 0, nx, ny, nz)
    data = a.astype(a.dtype.newbyteorder(">")).tobytes()
    return encode_message("IMAGE", device, hdr + data, timestamp)


def encode_transform(matrix4: np.ndarray, device="ProbeToReference", timestamp=None) -> bytes:
    m = np.asarray(matrix4, float)
    vals = [m[0, 0], m[1, 0], m[2, 0], m[0, 1], m[1, 1], m[2, 1], m[0, 2], m[1, 2], m[2, 2], m[0, 3], m[1, 3], m[2, 3]]
    return encode_message("TRANSFORM", device, struct.pack(">12f", *vals), timestamp)


def decode_image(body: bytes) -> Tuple[np.ndarray, Tuple[float, float, float]]:
    (ver, ncomp, stype, endian, coord, nx, ny, nz, *rest) = struct.unpack(">HBBBB3H12f3H3H", body[:72])
    mat = np.array(rest[:12], float)
    t, s, n = mat[0:3], mat[3:6], mat[6:9]
    spacing = (float(np.linalg.norm(t)), float(np.linalg.norm(s)), float(np.linalg.norm(n)))
    sub = rest[12:]
    sx, sy, sz = sub[3], sub[4], sub[5]
    dt = np.dtype(_SCALAR[stype]).newbyteorder(">" if endian == 1 else "<")
    arr = np.frombuffer(body[72:], dtype=dt, count=sx * sy * sz * ncomp)
    arr = arr.reshape(sz, sy, sx, ncomp) if ncomp > 1 else arr.reshape(sz, sy, sx)
    return arr.astype(arr.dtype.newbyteorder("=")), spacing


def decode_transform(body: bytes) -> np.ndarray:
    v = struct.unpack(">12f", body[:48])
    m = np.eye(4)
    m[:3, 0] = v[0:3]; m[:3, 1] = v[3:6]; m[:3, 2] = v[6:9]; m[:3, 3] = v[9:12]
    return m


def read_message(sock_or_file) -> Optional[IGTLMessage]:
    recv = (lambda n: _recv_exact(sock_or_file, n)) if hasattr(sock_or_file, "recv") else sock_or_file.read
    hdr = recv(HEADER_SIZE)
    if not hdr or len(hdr) < HEADER_SIZE:
        return None
    ver, typ, dev, ts, size, crc = struct.unpack(HEADER_FMT, hdr)
    body = recv(size)
    return IGTLMessage(typ.rstrip(b"\0").decode(), dev.rstrip(b"\0").decode(), _igtl_to_ts(ts), body, crc64(body) == crc)


def _recv_exact(sock, n: int) -> bytes:
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            return buf
        buf += chunk
    return buf


class OpenIGTLinkSource(AcquisitionSource):
    """Live source reading IMAGE (+ optional TRANSFORM) messages from an OpenIGTLink server (e.g. PLUS).

    The most recent TRANSFORM whose device name matches ``pose_device`` is attached
    to each subsequent image as a KNOWN pose *from the tracker*. Temporal
    calibration between image and tracker streams is the responsibility of the
    upstream PLUS configuration; SonoGuide records but does not correct it.
    """
    mode = AcquisitionMode.LIVE

    def __init__(self, host="127.0.0.1", port=18944, image_device: Optional[str] = None,
                 pose_device: Optional[str] = "ProbeToReference", timeout=5.0, max_frames: Optional[int] = None):
        super().__init__()
        self.host, self.port, self.image_device, self.pose_device = host, port, image_device, pose_device
        self.timeout, self.max_frames = timeout, max_frames
        self.name = f"igtl://{host}:{port}"
        self.sock = None
        self.metadata.pose_tracking = MetaField.unavailable("no TRANSFORM received yet")
        self.crc_failures = 0

    def open(self):
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        return self

    def close(self):
        if self.sock:
            self.sock.close()
            self.sock = None

    def frames(self) -> Iterator[Frame]:
        if self.sock is None:
            self.open()
        pose = None
        i = 0
        while self.max_frames is None or i < self.max_frames:
            msg = read_message(self.sock)
            if msg is None:
                break
            if not msg.crc_ok:
                self.crc_failures += 1
                continue
            if msg.type == "TRANSFORM" and (self.pose_device is None or msg.device == self.pose_device):
                m = decode_transform(msg.body)
                pose = Pose(m[:3, 3], m[:3, :3], Provenance.KNOWN, f"OpenIGTLink TRANSFORM '{msg.device}'")
                self.metadata.pose_tracking = MetaField.known(msg.device, "OpenIGTLink TRANSFORM stream")
            elif msg.type == "IMAGE" and (self.image_device is None or msg.device == self.image_device):
                arr, spacing = decode_image(msg.body)
                self.metadata.pixel_spacing = MetaField.known((spacing[1], spacing[0]), "OpenIGTLink IMAGE matrix", "mm/px")
                yield Frame(index=i, timestamp_s=MetaField.known(msg.timestamp, "OpenIGTLink header timestamp", "s"),
                            image=to_gray_uint8(arr[0]), pose=pose)
                i += 1
