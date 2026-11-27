"""View-recognition models.

All CNNs take a single-channel image in [0,1] and return a dict with
``plane`` logits (6 FETAL_PLANES_DB classes), ``brain`` logits (TT/TC/TV
sub-plane, only meaningful for brain images) and a penultimate ``feat`` vector
(used for Mahalanobis OOD scoring).
"""
from __future__ import annotations

from typing import Dict

import torch
import torch.nn as nn
import torchvision

IMAGENET_MEAN = 0.449
IMAGENET_STD = 0.226


class MultiHead(nn.Module):
    def __init__(self, backbone: nn.Module, feat_dim: int, n_plane: int = 6, n_brain: int = 3, dropout: float = 0.2,
                 normalize_imagenet: bool = False):
        super().__init__()
        self.backbone = backbone
        self.drop = nn.Dropout(dropout)
        self.plane = nn.Linear(feat_dim, n_plane)
        self.brain = nn.Linear(feat_dim, n_brain)
        self.normalize_imagenet = normalize_imagenet

    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        if self.normalize_imagenet:
            x = (x - IMAGENET_MEAN) / IMAGENET_STD
        f = self.backbone(x)
        h = self.drop(f)
        return {"plane": self.plane(h), "brain": self.brain(h), "feat": f}


class SmallCNN(nn.Module):
    """Compact CNN trained from scratch (no external weights); ~0.2 M parameters at width 24."""

    def __init__(self, width: int = 32):
        super().__init__()
        w = width
        def blk(i, o):
            return nn.Sequential(nn.Conv2d(i, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
                                 nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
                                 nn.MaxPool2d(2))
        self.net = nn.Sequential(blk(1, w), blk(w, w * 2), blk(w * 2, w * 4), blk(w * 4, w * 4),
                                 nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.out_dim = w * 4

    def forward(self, x):
        return self.net(x)


def _first_conv_to_gray(conv: nn.Conv2d) -> nn.Conv2d:
    new = nn.Conv2d(1, conv.out_channels, conv.kernel_size, conv.stride, conv.padding, bias=conv.bias is not None)
    with torch.no_grad():
        new.weight.copy_(conv.weight.sum(dim=1, keepdim=True))
        if conv.bias is not None:
            new.bias.copy_(conv.bias)
    return new


def build_model(arch: str, pretrained: bool = True, imagenet_norm=None) -> MultiHead:
    """``pretrained`` controls weight download; ``imagenet_norm`` controls input normalisation
    and defaults to ``pretrained``. When re-building a trained checkpoint for inference pass
    ``pretrained=False, imagenet_norm=<value used in training>`` — otherwise inputs are not
    normalised as in training (a bug found and fixed in v0.1; see docs/execution_log.md)."""
    norm = pretrained if imagenet_norm is None else imagenet_norm
    if arch == "smallcnn":
        b = SmallCNN(24)
        return MultiHead(b, b.out_dim)
    if arch == "mobilenet_v3_small":
        w = torchvision.models.MobileNet_V3_Small_Weights.IMAGENET1K_V1 if pretrained else None
        m = torchvision.models.mobilenet_v3_small(weights=w)
        m.features[0][0] = _first_conv_to_gray(m.features[0][0])
        b = nn.Sequential(m.features, nn.AdaptiveAvgPool2d(1), nn.Flatten())
        return MultiHead(b, 576, normalize_imagenet=norm)
    if arch == "resnet18":
        w = torchvision.models.ResNet18_Weights.IMAGENET1K_V1 if pretrained else None
        m = torchvision.models.resnet18(weights=w)
        m.conv1 = _first_conv_to_gray(m.conv1)
        m.fc = nn.Identity()
        return MultiHead(m, 512, normalize_imagenet=norm)
    if arch == "efficientnet_b0":
        w = torchvision.models.EfficientNet_B0_Weights.IMAGENET1K_V1 if pretrained else None
        m = torchvision.models.efficientnet_b0(weights=w)
        m.features[0][0] = _first_conv_to_gray(m.features[0][0])
        b = nn.Sequential(m.features, nn.AdaptiveAvgPool2d(1), nn.Flatten())
        return MultiHead(b, 1280, normalize_imagenet=norm)
    raise ValueError(arch)


def count_params(m: nn.Module) -> int:
    return sum(p.numel() for p in m.parameters())


def model_from_checkpoint(ck) -> MultiHead:
    """Rebuild a trained view model exactly as it was trained (incl. input normalisation)."""
    m = build_model(ck["arch"], pretrained=False, imagenet_norm=bool((ck.get("config") or {}).get("pretrained", False)))
    m.load_state_dict(ck["state_dict"])
    m.eval()
    return m
