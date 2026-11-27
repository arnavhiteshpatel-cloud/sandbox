"""Guidance engine with explicit evidence levels and abstention.

Level 1 — acquisition feedback: which criteria/structures are met or missing, and
          whether the target view is obtained. Source: anatomical-adequacy report.
Level 2 — relative improvement: are recent changes improving or worsening the
          target-view evidence? Source: temporal trend with a bootstrap CI.
Level 3 — directional probe guidance: which movement is likely to improve the view.
          ONLY issued in a mode where spatial ground truth exists to evaluate it: in
          SonoGuide v0.1 that is the simulator (policies trained and benchmarked against
          known simulator pose). Not validated on any real data. For recorded or live data without validated
          pose information Level 3 ABSTAINS — an image classifier alone does not
          reveal which physical movement corrects a view.
Level 4 — closed-loop navigation: Level 3 updated every step (simulation only).

Pressure/compression guidance is never issued (no sensing; not inferable from an
image alone in this system).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional

from ..core.types import AcquisitionMode


@dataclass
class GuidanceMessage:
    level: int
    text: str
    abstained: bool
    reason: str = ""
    evidence: Dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)


@dataclass
class GuidanceOutput:
    messages: List[GuidanceMessage]
    highest_level_issued: int

    def to_dict(self):
        return {"messages": [m.to_dict() for m in self.messages], "highest_level_issued": self.highest_level_issued}


def level1(adequacy: Optional[Dict], reliability_abstain: bool, reasons: List[str]) -> GuidanceMessage:
    if reliability_abstain:
        return GuidanceMessage(1, "Unable to assess this frame reliably.", True, "; ".join(reasons))
    if adequacy is None:
        return GuidanceMessage(1, "No protocol selected.", True, "no target protocol")
    failed = [c for c in adequacy["criteria"] if c["status"] == "fail"]
    unc = [c for c in adequacy["criteria"] if c["status"] == "uncertain"]
    if adequacy["adequate"] is True:
        txt = "Target-view criteria assessed by SonoGuide are met (structure-level criteria not assessed)."
    elif failed:
        txt = "Not yet the target view. Unmet: " + "; ".join(c["description"].rstrip(".") for c in failed[:3]) + "."
    else:
        txt = "Uncertain: " + "; ".join(c["description"] for c in unc[:3]) + "."
    return GuidanceMessage(1, txt, False, evidence={"failed": [c["key"] for c in failed], "uncertain": [c["key"] for c in unc],
                                                    "visible": adequacy.get("visible", []), "missing": adequacy.get("missing", [])})


def level2(trend: Optional[Dict], reliability_abstain: bool) -> GuidanceMessage:
    if reliability_abstain:
        return GuidanceMessage(2, "No trend reported.", True, "current frames unreliable")
    if trend is None or trend["trend"] == "insufficient_history":
        return GuidanceMessage(2, "Collecting history…", True, "insufficient frames for a trend estimate")
    t = trend["trend"]
    txt = {"improving": "Target-view evidence increased over recent frames.",
           "worsening": "Target-view evidence decreased over recent frames (cause unknown: probe or subject motion).",
           "no_reliable_change": "No reliable change in target-view evidence."}[t]
    return GuidanceMessage(2, txt, t == "no_reliable_change", "" if t != "no_reliable_change" else "change within uncertainty",
                           evidence=trend)


def level3(mode: AcquisitionMode, policy_output: Optional[Dict]) -> GuidanceMessage:
    if mode != AcquisitionMode.SIMULATION or policy_output is None:
        return GuidanceMessage(3, "No directional guidance.", True,
                               "no validated source of spatial information for this input "
                               "(directional guidance is only available in simulation in v0.1)")
    if policy_output.get("abstain"):
        return GuidanceMessage(3, "No directional guidance.", True, policy_output.get("reason", "policy uncertain"), policy_output)
    return GuidanceMessage(3, policy_output["text"], False, evidence=policy_output)


def build_guidance(mode: AcquisitionMode, adequacy: Optional[Dict], trend: Optional[Dict], reliability_abstain: bool,
                   reasons: List[str], policy_output: Optional[Dict] = None) -> GuidanceOutput:
    msgs = [level1(adequacy, reliability_abstain, reasons), level2(trend, reliability_abstain), level3(mode, policy_output)]
    hi = max([m.level for m in msgs if not m.abstained], default=0)
    return GuidanceOutput(msgs, hi)
