import json
import os
import socket
import threading

import cv2
import numpy as np
import pytest

from sonoguide.core.types import MetaField, Provenance, to_gray_uint8
from sonoguide.ingest import InMemorySource, SimulatedLiveSource, open_source
from sonoguide.ingest import igtl


def test_metafield_provenance_and_serialisation():
    k = MetaField.known(30.0, "header", "Hz")
    e = MetaField.estimated(29.97, "timestamps", "Hz")
    u = MetaField.unavailable("no data")
    assert k.is_known and not e.is_known and u.provenance == Provenance.UNAVAILABLE
    assert json.dumps([k.to_dict(), e.to_dict(), u.to_dict()])


def test_to_gray_uint8_handles_rgb_and_float():
    rgb = np.zeros((10, 12, 3), np.uint8); rgb[..., 0] = 255
    g = to_gray_uint8(rgb)
    assert g.shape == (10, 12) and g.dtype == np.uint8 and abs(int(g[0, 0]) - 76) <= 1
    f = to_gray_uint8(np.linspace(0, 1, 100).reshape(10, 10))
    assert f.min() == 0 and f.max() == 255


def test_video_roundtrip_and_sidecar(tmp_path):
    p = str(tmp_path / "clip.avi")
    vw = cv2.VideoWriter(p, cv2.VideoWriter_fourcc(*"MJPG"), 20, (64, 48), False)
    for i in range(10):
        vw.write(np.full((48, 64), i * 20, np.uint8))
    vw.release()
    json.dump({"imaging_depth": 120}, open(str(tmp_path / "clip.json"), "w"))
    src = open_source(p)
    assert src.metadata.frame_rate.is_known and abs(src.metadata.frame_rate.value - 20) < 1e-6
    assert src.metadata.imaging_depth.is_known and src.metadata.imaging_depth.source == "user sidecar metadata"
    assert src.metadata.probe_type.provenance == Provenance.UNAVAILABLE
    frames = list(src.frames())
    assert len(frames) == 10 and frames[3].image.shape == (48, 64)
    assert frames[5].timestamp_s.value == pytest.approx(0.25, abs=0.06)


def test_image_sequence(tmp_path):
    for i in range(3):
        cv2.imwrite(str(tmp_path / f"f{i}.png"), np.full((20, 20), 40 * i, np.uint8))
    src = open_source(str(tmp_path))
    assert len(src) == 3
    assert src.metadata.frame_rate.provenance == Provenance.UNAVAILABLE
    assert src.get_frame(2).image[0, 0] == 80


def test_dicom_regions_and_timing(tmp_path):
    pydicom = pytest.importorskip("pydicom")
    from pydicom.dataset import Dataset, FileDataset, FileMetaDataset
    from pydicom.uid import ExplicitVRLittleEndian, generate_uid
    meta = FileMetaDataset(); meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.3.1"
    meta.MediaStorageSOPInstanceUID = generate_uid(); meta.TransferSyntaxUID = ExplicitVRLittleEndian
    path = str(tmp_path / "us.dcm")
    ds = FileDataset(path, {}, file_meta=meta, preamble=b"\0" * 128)
    ds.Modality = "US"; ds.Manufacturer = "Acme"; ds.NumberOfFrames = 4; ds.Rows = 32; ds.Columns = 40
    ds.SamplesPerPixel = 1; ds.PhotometricInterpretation = "MONOCHROME2"; ds.BitsAllocated = 8; ds.BitsStored = 8
    ds.HighBit = 7; ds.PixelRepresentation = 0; ds.FrameTime = "50"
    r = Dataset(); r.PhysicalUnitsXDirection = 3; r.PhysicalUnitsYDirection = 3; r.PhysicalDeltaX = 0.02; r.PhysicalDeltaY = 0.025
    r.RegionLocationMinY0 = 0; r.RegionLocationMaxY1 = 31; r.RegionSpatialFormat = 1
    ds.SequenceOfUltrasoundRegions = [r]
    ds.PixelData = np.arange(4 * 32 * 40, dtype=np.uint8).tobytes()
    ds.save_as(path, enforce_file_format=True)
    src = open_source(path)
    md = src.metadata
    assert len(src) == 4
    assert md.frame_rate.value == pytest.approx(20.0) and md.frame_rate.is_known
    assert md.pixel_spacing.value == pytest.approx((0.25, 0.2))
    assert md.manufacturer.value == "Acme" and md.device_model.provenance == Provenance.UNAVAILABLE
    assert src.get_frame(2).timestamp_s.value == pytest.approx(0.1)


def test_simulated_live_drops_frames_when_consumer_slow():
    src = InMemorySource([np.zeros((8, 8), np.uint8)] * 20, fps=100)
    live = SimulatedLiveSource(src, fps=100, realtime=True)
    import time
    got = []
    for f in live.frames():
        got.append(f.index); time.sleep(0.03)
    assert live.dropped > 0 and got[-1] == 19 and len(got) < 20


def test_igtl_crc_and_image_transform_roundtrip():
    assert igtl.crc64(b"") == 0
    img = (np.arange(30 * 40) % 251).astype(np.uint8).reshape(30, 40)
    msg = igtl.encode_image(img, spacing_mm=(0.3, 0.3, 1.0), timestamp=12.5)
    T = np.eye(4); T[:3, 3] = [1, 2, 3]
    tmsg = igtl.encode_transform(T, device="ProbeToReference", timestamp=12.4)
    srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1); port = srv.getsockname()[1]

    def serve():
        c, _ = srv.accept(); c.sendall(tmsg + msg + msg); c.close()
    th = threading.Thread(target=serve); th.start()
    src = igtl.OpenIGTLinkSource("127.0.0.1", port, max_frames=2)
    frames = list(src.frames()); th.join(); srv.close()
    assert len(frames) == 2 and src.crc_failures == 0
    assert np.array_equal(frames[0].image, img)
    assert frames[0].pose is not None and np.allclose(frames[0].pose.position_mm, [1, 2, 3])
    assert frames[0].timestamp_s.value == pytest.approx(12.5, abs=1e-6)
    assert src.metadata.pixel_spacing.value == pytest.approx((0.3, 0.3))
