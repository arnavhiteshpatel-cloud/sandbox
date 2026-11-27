#!/usr/bin/env python3
"""Build demo acquisitions for the workstation (written to data/demo/, not committed).

1. sim_sweep_tt.mp4 + .json  — SYNTHETIC simulator sweep from an off-target start to the TT
   plane (oracle trajectory), 30 fps. Pixel spacing known from simulator geometry.
2. sim_sweep_tt.dcm          — the same sweep as a multi-frame US DICOM with an ultrasound
   region calibration and FrameTime (exercises the DICOM path; synthetic content).
3. fetal_stills_sequence/    — real FETAL_PLANES_DB test images from several patients, as an
   IMAGE SEQUENCE (not a video; CC BY 4.0, Burgos-Artizzu et al. 2020).
4. camus_4ch_patientXXXX.mp4 — real cardiac cine loops from CAMUS if downloaded (CC BY-NC-SA,
   research only) — an OUT-OF-SCOPE exam: SonoGuide is expected to abstain.
"""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import cv2
import numpy as np

from sonoguide import datasets as D
from sonoguide.nav.data import oracle_action, STOP
from sonoguide.sim.env import NavigationEnv
from sonoguide.sim.render import ProbeGeometry, _scan_conversion
from sonoguide.sim.probe import ProbePose

OUT = os.path.join(D.ROOT, "data", "demo"); os.makedirs(OUT, exist_ok=True)
g = ProbeGeometry(out_size=320)
env = NavigationEnv(g, max_steps=200)
obs = env.reset(77, subject_seed=1042)
frames = [obs.image]
for _ in range(120):
    a = oracle_action(obs.gt.correction, obs.gt.adequate)
    if a == STOP:
        break
    p0 = env.pose
    obs, *_ = env.step(a)
    frames += [obs.image] * 3
frames += [obs.image] * 45   # hold on target
mmpp = _scan_conversion(g)[3]
vw = cv2.VideoWriter(os.path.join(OUT, "sim_sweep_tt.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 30, (g.out_size, g.out_size), False)
for f in frames:
    vw.write(f)
vw.release()
json.dump({"description": "SYNTHETIC simulator sweep to the TT plane (oracle trajectory). Not real ultrasound.",
           "pixel_spacing": [mmpp, mmpp], "imaging_depth": g.depth_mm, "probe_type": "virtual curvilinear (simulator)",
           "device_model": "SonoGuide simulator v0.1"}, open(os.path.join(OUT, "sim_sweep_tt.json"), "w"), indent=1)

# DICOM version
import pydicom
from pydicom.dataset import Dataset, FileDataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, generate_uid
meta = FileMetaDataset(); meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.3.1"; meta.MediaStorageSOPInstanceUID = generate_uid()
meta.TransferSyntaxUID = ExplicitVRLittleEndian
ds = FileDataset(os.path.join(OUT, "sim_sweep_tt.dcm"), {}, file_meta=meta, preamble=b"\0" * 128)
ds.SOPClassUID = meta.MediaStorageSOPClassUID; ds.SOPInstanceUID = meta.MediaStorageSOPInstanceUID
ds.Modality = "US"; ds.Manufacturer = "SonoGuide (synthetic)"; ds.ManufacturerModelName = "Simulator v0.1"; ds.PatientName = "SYNTHETIC^PHANTOM"
sub = frames[::3]
ds.NumberOfFrames = len(sub); ds.Rows, ds.Columns = g.out_size, g.out_size; ds.SamplesPerPixel = 1; ds.PhotometricInterpretation = "MONOCHROME2"
ds.BitsAllocated = 8; ds.BitsStored = 8; ds.HighBit = 7; ds.PixelRepresentation = 0; ds.FrameTime = "100"
r = Dataset(); r.RegionSpatialFormat = 1; r.RegionDataType = 1; r.RegionFlags = 0
r.RegionLocationMinX0, r.RegionLocationMinY0, r.RegionLocationMaxX1, r.RegionLocationMaxY1 = 0, 0, g.out_size - 1, g.out_size - 1
r.PhysicalUnitsXDirection = 3; r.PhysicalUnitsYDirection = 3; r.PhysicalDeltaX = mmpp / 10; r.PhysicalDeltaY = mmpp / 10
ds.SequenceOfUltrasoundRegions = [r]
ds.PixelData = np.stack(sub).astype(np.uint8).tobytes()
ds.is_little_endian = True; ds.is_implicit_VR = False
ds.save_as(os.path.join(OUT, "sim_sweep_tt.dcm"), enforce_file_format=True)

# real still-image sequence
arr, df = D.load_processed("fetal_planes", "160")
seq = os.path.join(OUT, "fetal_stills_sequence"); os.makedirs(seq, exist_ok=True)
te = df[df.split == "test"]
pick = []
for cls in ["Fetal brain", "Fetal abdomen", "Fetal femur", "Fetal thorax", "Other"]:
    pick += list(te[te.Plane == cls].sample(4, random_state=1).index)
raw = os.path.join(D.RAW, "fetal_planes", "Images")
for k, i in enumerate(pick):
    im = cv2.imread(os.path.join(raw, df.Image_name[i] + ".png"), cv2.IMREAD_GRAYSCALE)
    for rep in range(6):
        cv2.imwrite(os.path.join(seq, f"frame_{k * 6 + rep:04d}.png"), im)
json.dump({"description": "Real FETAL_PLANES_DB test images (CC BY 4.0) shown as an image sequence; NOT a video.", "frame_rate": 6},
          open(os.path.join(OUT, "fetal_stills_sequence.json"), "w"))

# CAMUS cine (if present)
import importlib.util
if importlib.util.find_spec("nibabel"):
    import nibabel as nib
    for f in sorted(glob.glob(os.path.join(D.RAW, "camus", "patient000*", "*_4CH_half_sequence.nii.gz")))[:2]:
        v = np.asarray(nib.load(f).dataobj)
        v = np.transpose(v, (2, 1, 0)) if v.ndim == 3 else v
        name = os.path.basename(f).replace("_half_sequence.nii.gz", "")
        h, w = v.shape[1:]
        vw = cv2.VideoWriter(os.path.join(OUT, f"camus_{name}.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 15, (w, h), False)
        for _ in range(3):
            for fr in v:
                vw.write(np.clip(fr, 0, 255).astype(np.uint8))
        vw.release()
        json.dump({"description": "Real CAMUS cardiac apical-4-chamber cine (CC BY-NC-SA 4.0, research only). OUT-OF-SCOPE exam — SonoGuide should abstain."},
                  open(os.path.join(OUT, f"camus_{name}.json"), "w"))
print(sorted(os.listdir(OUT)))
