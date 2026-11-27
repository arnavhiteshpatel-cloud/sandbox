"""Model export for deployment: ONNX (FP32) and statically-quantised INT8 ONNX.

Core ML export (for Apple Neural Engine) is provided as a function but was NOT
executed in the development container (Linux, no coremltools); it must be run
and validated on a Mac before any claim about on-device performance.
"""
from __future__ import annotations

import os
from typing import Optional

import numpy as np
import torch

from ..views.models import build_model


class _Wrap(torch.nn.Module):
    def __init__(self, m):
        super().__init__(); self.m = m

    def forward(self, x):
        o = self.m(x)
        return o["plane"], o["brain"], o["feat"]


def export_onnx(ckpt_path: str, out_path: Optional[str] = None) -> str:
    ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    m = build_model(ck["arch"], pretrained=False); m.load_state_dict(ck["state_dict"]); m.eval()
    s = ck["input_size"]
    out_path = out_path or ckpt_path.replace(".pt", ".onnx")
    torch.onnx.export(_Wrap(m), torch.zeros(1, 1, s, s), out_path, input_names=["image"],
                      output_names=["plane", "brain", "feat"], dynamic_axes={"image": {0: "n"}, "plane": {0: "n"}, "brain": {0: "n"}, "feat": {0: "n"}},
                      opset_version=17, dynamo=False)
    return out_path


def quantize_int8(onnx_path: str, calib_images: np.ndarray, out_path: Optional[str] = None) -> str:
    """Static QDQ INT8 quantisation with calibration images (float32 N×S×S in [0,1])."""
    from onnxruntime.quantization import CalibrationDataReader, QuantFormat, QuantType, quantize_static
    from onnxruntime.quantization.shape_inference import quant_pre_process

    class Reader(CalibrationDataReader):
        def __init__(self, data):
            self.it = iter([{"image": d[None, None].astype(np.float32)} for d in data])

        def get_next(self):
            return next(self.it, None)

    pre = onnx_path.replace(".onnx", ".pre.onnx")
    quant_pre_process(onnx_path, pre)
    out_path = out_path or onnx_path.replace(".onnx", ".int8.onnx")
    quantize_static(pre, out_path, Reader(calib_images), quant_format=QuantFormat.QDQ, activation_type=QuantType.QUInt8,
                    weight_type=QuantType.QInt8, per_channel=True)
    os.remove(pre)
    return out_path


def export_coreml(ckpt_path: str, out_path: str):  # pragma: no cover - requires macOS + coremltools
    """Untested here. Requires `pip install coremltools` on macOS."""
    import coremltools as ct
    ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    m = build_model(ck["arch"], pretrained=False); m.load_state_dict(ck["state_dict"]); m.eval()
    s = ck["input_size"]
    tr = torch.jit.trace(_Wrap(m), torch.zeros(1, 1, s, s))
    ml = ct.convert(tr, inputs=[ct.TensorType(name="image", shape=(1, 1, s, s))], compute_units=ct.ComputeUnit.ALL)
    ml.save(out_path)
    return out_path
