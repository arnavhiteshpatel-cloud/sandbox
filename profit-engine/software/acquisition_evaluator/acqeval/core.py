from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

FACTORS = json.loads((Path(__file__).resolve().parent.parent / "data" / "valuation_factors.json").read_text())
OWNER_RATE = 40.0        # $/hour, estimated market cost of owner time (valuation_method step 1)
FREE_HOURS = 1.0         # hours/week not charged
MAX_BID_MULTIPLE = 2.5   # buyer policy: never bid above 2.5x conservative SDE (30-month payback), whatever the market pays.
#                          Documented deviation from valuation_factors.json (which caps at the type p75 only): the
#                          effective cap is min(type p75, 2.5x). Every type p75 is >= 2.5x except YouTube/Agency (2.5),
#                          so in practice the 2.5x policy is the binding cap and positive adjustments rarely matter.
UNVERIFIED_VERDICT = "UNVERIFIED — do not bid until read-only processor + bank access"


def payback_hurdle(price: float) -> int:
    """Max payback months at a given price. <$25k: 30; $25k-$100k: 36 (valuation_method step 7, estimated).
    Above $100k the method was silent; buyer policy fixes it at 36 months too (never looser than smaller deals)."""
    return 30 if price < 25_000 else 36

TYPE_SEGMENT = {  # listing type -> Empire Flippers sold-data segment
    "saas": "SaaS", "subscription": "Subscription", "application": "Application", "extension": "Application",
    "wp_plugin": "Application", "content": "Display Advertising (content)", "affiliate": "Affiliate",
    "amazon_associates": "Amazon Associates", "ecommerce": "eCommerce", "fba": "Amazon FBA", "kdp": "Amazon KDP",
    "youtube": "YouTube", "agency": "Agency", "digital_product": "Digital Product", "dropshipping": "DropShipping",
}
TYPE_SEGMENT["marketplace_app"] = "Application"   # plugin/add-on/app/API sold through a third-party marketplace or app store
RECURRING_TYPES = {"saas", "subscription", "application", "extension", "wp_plugin", "marketplace_app"}
PLATFORM_TYPES = {"extension", "wp_plugin", "marketplace_app", "fba", "kdp", "youtube", "amazon_associates"}

# Restricted / policy-grey categories (valuation_factors.json risk_adjustments.policy_grey_category and
# listing_screening_rules.restricted_category). Matched as whole words after folding "-", "_", "/" to spaces, so
# "sponsored-post" and "link selling" match but "signals" does not fire inside "signalsmith".
RESTRICTED_KEYWORDS = {
    "iptv": r"iptv",
    "casino": r"casinos?",
    "betting": r"betting|sportsbook|gambling",
    "guest post": r"guest posts?|guest posting",
    "sponsored post": r"sponsored posts?",
    "link selling": r"link selling|selling links|links? for sale|paid links?|link sales|pbn",
    "homework": r"homework",
    "humanizer": r"humani[sz]er|humani[sz]ing",
    "rewriter": r"rewriter|rewriting|re writing|article spinn(?:er|ing)|spinner|spinning|paraphras(?:er|ing)",
    "signals": r"(?:crypto|trading|forex|fx|stock|options|betting) signals?|signals? (?:group|service|channel|bot)",
}
_RESTRICTED_RE = {k: re.compile(r"\b(?:" + v + r")\b") for k, v in RESTRICTED_KEYWORDS.items()}


def restricted_categories(*texts: str) -> list[str]:
    """Restricted-category keywords found as whole words in any of `texts` (title, business type, notes)."""
    blob = " ".join(re.sub(r"[-_/]+", " ", (t or "").lower()) for t in texts)
    return [k for k, rx in _RESTRICTED_RE.items() if rx.search(blob)]


# Bulk-screen business-type map. Applied to the main type (text outside parentheses) first; the parenthetical is a
# description ("SaaS (AI KDP puzzle-book generator)" is SaaS, a tool for KDP authors, not a KDP catalogue).
# First match wins; specific types (KDP, SaaS, ...) come before the generic "store" rule (audit N-4).
# Nothing defaults to SaaS: an unmatched type returns None ("classify manually").
BUSINESS_TYPE_MAP = [
    (r"amazon kdp|\bkdp\b|kindle|e ?books?|low content books?|book catalogue|publishing", "kdp"),
    (r"amazon fba|\bfba\b", "fba"),
    (r"amazon associates", "amazon_associates"),
    (r"youtube channel|^youtube\b|tiktok account|instagram account", "youtube"),
    (r"drop ?shipping", "dropshipping"),
    (r"\bagency\b|done for you service", "agency"),
    (r"newsletter|membership|subscription box|paid community", "subscription"),
    (r"^content\b|content site|niche site|\bblog\b", "content"),
    (r"wordpress|\bwp\b", "wp_plugin"),
    (r"chrome extension|browser extension|firefox add ?on|\bextension\b", "extension"),
    (r"micro ?saas|\bsaas\b|software as a service|web app|\bsoftware\b", "saas"),
    (r"plugin|add ?on|\bapi\b|ios app|android app|mobile app|\bapp\b|shopify app", "marketplace_app"),
    (r"e ?commerce|shopify store|online store|\bstore\b", "ecommerce"),
    (r"digital products?|templates?|courses?|printables?", "digital_product"),
    (r"affiliate site|affiliate blog", "affiliate"),
    (r"content|blog|niche site|website|directory|news site|display ads", "content"),
]
_TYPE_RX = [(re.compile(rx), t) for rx, t in BUSINESS_TYPE_MAP]


def classify_business_type(text: str):
    """Map a free-text marketplace business type to an evaluator type, or None if it cannot be classified.
    Content sites monetised by affiliate links are 'affiliate'; by Amazon Associates, 'amazon_associates'."""
    raw = re.sub(r"[-_/+]+", " ", (text or "").lower())
    main = re.sub(r"\([^)]*\)", " ", raw).strip()
    for part in (main, raw):
        for rx, t in _TYPE_RX:
            if rx.search(part):
                if t == "content":
                    if "amazon associates" in raw:
                        return "amazon_associates"
                    if re.search(r"\baffiliate\b", raw):
                        return "affiliate"
                return t
    return None


SHARE_FIELDS = ("monthly_churn", "top_customer_share", "google_organic_share", "recurring_share", "api_cost_share")


def validate(l: "Listing") -> tuple["Listing", list[str]]:
    """Range-check inputs. Shares given as percentages (1 < x <= 100, e.g. 55 for 55%) are normalised to fractions
    with a warning; impossible values raise ValueError. Returns (clean listing, warnings)."""
    warns, changes = [], {}
    for f in ("asking_price", "ttm_net_profit", "last3m_net_profit", "ttm_revenue", "documented_addbacks",
              "ad_spend_not_in_profit", "api_costs_not_in_profit", "owner_hours_week", "age_months",
              "processor_history_months") + SHARE_FIELDS:
        v = getattr(l, f)
        if v is None:
            continue
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"{f} must be a number, got {v!r}")
        if math.isnan(v) or math.isinf(v):
            raise ValueError(f"{f} must be a finite number, got {v!r}")
    if l.asking_price <= 0:
        raise ValueError(f"asking_price must be > 0, got {l.asking_price!r}")
    for f in ("documented_addbacks", "ad_spend_not_in_profit", "api_costs_not_in_profit", "owner_hours_week",
              "age_months", "processor_history_months", "ttm_revenue"):
        v = getattr(l, f)
        if v is not None and v < 0:
            raise ValueError(f"{f} must be >= 0, got {v!r}")
    if l.owner_hours_week > 168:
        raise ValueError(f"owner_hours_week {l.owner_hours_week!r} exceeds 168 hours in a week")
    for f in SHARE_FIELDS:
        v = getattr(l, f)
        if v is None:
            continue
        if v < 0 or v > 100:
            raise ValueError(f"{f} must be a fraction 0-1 (or a percentage 0-100), got {v!r}")
        if f == "monthly_churn" and 0.2 <= v <= 1:
            warns.append(f"monthly_churn {v:g} read as {v:.0%} a month, which is very high. If you meant {v:g}%, "
                         f"enter {v / 100:g}.")
        if v > 1:
            changes[f] = v / 100
            warns.append(f"{f} given as {v:g}: read as {v:g}% ({v / 100:g}). Enter shares as fractions (0.55 = 55%).")
    return (replace(l, **changes) if changes else l), warns


def _seg(name):
    for m in FACTORS["base_multiples"]:
        if m["segment"] == f"EF sold 2023-2026 / {name}":
            return m
    raise KeyError(name)


# Each price band's median is anchored at the band's midpoint and interpolated linearly in between, so a dollar of
# SDE never moves the bid by a step (auditor finding N-3: a $50 SDE change used to move the max bid by 20%).
_BAND_ANCHORS = [(25_000, "price <$50k"), (75_000, "price $50k-$100k"), (175_000, "price $100k-$250k"),
                 (625_000, "price $250k-$1M"), (1_500_000, "price $1M+")]
SMALL_SAAS_RAMP = (35_000, 65_000)  # SaaS band weight falls from 1.0 to the normal 0.5 across this value range


def _band_median(value):
    pts = [(x, _seg(n)["median"]) for x, n in _BAND_ANCHORS]
    if value <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if value <= x1:
            return y0 + (y1 - y0) * (value - x0) / (x1 - x0)
    return pts[-1][1]


def _band_weight(type_, value):
    """Weight of the price-band median in the base multiple: 0.5 normally; small SaaS deals lean on the band
    (1.0 at or below $35k of indicative value, falling linearly to 0.5 at $65k)."""
    if type_ != "saas":
        return 0.5
    lo, hi = SMALL_SAAS_RAMP
    if value <= lo:
        return 1.0
    if value >= hi:
        return 0.5
    return 1.0 - 0.5 * (value - lo) / (hi - lo)


@dataclass
class Listing:
    name: str
    type: str
    asking_price: float
    ttm_net_profit: float                      # seller-reported unless verified
    last3m_net_profit: float | None = None     # sum of last 3 months
    ttm_revenue: float | None = None
    documented_addbacks: float = 0.0           # only add-backs with documents
    ad_spend_not_in_profit: float = 0.0        # annual paid acquisition NOT already deducted
    api_costs_not_in_profit: float = 0.0       # annual LLM/API/vendor costs NOT already deducted
    owner_hours_week: float = 0.0
    age_months: float | None = None
    monthly_churn: float | None = None         # logo churn, 0.05 = 5%
    top_customer_share: float | None = None
    google_organic_share: float | None = None
    recurring_share: float | None = None
    processor_history_months: float | None = None
    financials_verifiable: bool | None = None  # read-only processor + bank statements available?
    api_cost_share: float | None = None        # API cost / revenue
    title: str = ""
    url: str = ""
    verification_badge: bool | None = None
    notes: str = ""


@dataclass
class Result:
    listing: Listing
    sde_ttm: float = 0.0
    sde_conservative: float = 0.0
    base_multiple: float = 0.0
    adjustments: list = field(default_factory=list)
    multiple: float = 0.0
    max_bid: float = 0.0
    asking_multiple: float | None = None
    payback_months_at_ask: float | None = None
    payback_months_at_bid: float | None = None
    fatal: list = field(default_factory=list)
    screening_flags: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    verdict: str = ""
    dd: list = field(default_factory=list)


def screen(l: Listing) -> list[str]:
    """Listing-level red flags from Team F's screening rules (observed on Flippa)."""
    out = []
    t = (l.title or "").lower()
    annual = l.ttm_net_profit
    if annual >= 3600 and l.asking_price / max(annual, 1) < 1.0:
        out.append("implausible_multiple: asking < 1.0x claimed annual profit")
    m = re.findall(r"\$\s?([\d,.]+)\s?(k)?\s?/?\s?(mo|month)", t)
    if m:
        v = float(m[0][0].replace(",", "")) * (1000 if m[0][1] else 1)
        if annual and abs(v * 12 - annual) / annual > 0.2:
            out.append("headline_vs_card_mismatch: profit in title differs >20% from stated figures")
    for ph in ["newbie friendly", "no tech experience", "sign nda to watch", "turnkey", "passive income", "urgent"]:
        if ph in t:
            out.append(f"template_phrase: '{ph}'")
    for kw in restricted_categories(l.title, l.notes):
        out.append(f"restricted_category: '{kw}'")
    if l.verification_badge is False and l.asking_price < 50_000:
        out.append("no_verification_badge: full manual DD required before spending time")
    return out


def evaluate(l: Listing) -> Result:
    if l.type not in TYPE_SEGMENT:
        raise ValueError(f"unknown type {l.type!r}; one of {sorted(TYPE_SEGMENT)}")
    l, input_warnings = validate(l)
    r = Result(listing=l)
    r.warnings.extend(input_warnings)
    r.screening_flags = screen(l)
    owner_cost = max(0.0, l.owner_hours_week - FREE_HOURS) * OWNER_RATE * 52
    hidden = l.ad_spend_not_in_profit + l.api_costs_not_in_profit
    r.sde_ttm = l.ttm_net_profit + l.documented_addbacks - owner_cost - hidden
    if l.last3m_net_profit is not None:
        recent = (l.last3m_net_profit + l.documented_addbacks / 4 - owner_cost / 4 - hidden / 4) * 4
        r.sde_conservative = min(r.sde_ttm, recent)
    else:
        r.sde_conservative = r.sde_ttm
        r.warnings.append("No last-3-months profit given: conservative SDE equals TTM (request monthly P&L).")

    seg = _seg(TYPE_SEGMENT[l.type])
    # The price band is chosen from the BUYER's own indicative value (type median x conservative SDE), never from the
    # seller's asking price, so the max bid cannot be moved by where the seller sets the ask.
    band_value = max(r.sde_conservative, 0.0) * seg["median"]
    band_med = round(_band_median(band_value), 3)
    w = _band_weight(l.type, band_value)
    r.base_multiple = round(w * band_med + (1 - w) * seg["median"], 3)
    if w == 1.0:
        r.adjustments.append(("base", 0, f"small SaaS deal (indicative value ${band_value:,.0f} <= $35k): price-band "
                                         f"median {band_med}x (not SaaS-wide {seg['median']}x)"))
    else:
        r.adjustments.append(("base", 0, f"{1 - w:.0%}/{w:.0%} blend of {TYPE_SEGMENT[l.type]} median {seg['median']}x "
                                         f"and price-band median {band_med}x (interpolated at indicative value "
                                         f"${band_value:,.0f})"))
    turns = 0.0

    def adj(aid, t, why):
        nonlocal turns
        turns += t
        r.adjustments.append((aid, t, why))

    # fatal flags -> no bid
    if l.financials_verifiable is False:
        r.fatal.append("Financials not verifiable via read-only processor access + bank statements")
    if any(f.startswith("restricted_category") for f in r.screening_flags):
        r.fatal.append("Policy-grey / restricted category")
    if l.age_months is not None and l.age_months < 6:
        r.fatal.append("Less than 6 months of revenue: value as code/asset only")
    if l.top_customer_share is not None and l.top_customer_share > 0.40:
        r.fatal.append("Top customer > 40% of revenue")
    if r.sde_conservative <= 0:
        r.fatal.append("Conservative SDE is zero or negative after owner time and hidden costs")

    if l.age_months is not None and l.age_months < 12:
        adj("age_lt_12m", -1.0, "under 12 months of revenue")
    if l.last3m_net_profit is not None and l.ttm_net_profit > 0 and (l.last3m_net_profit * 4 / l.ttm_net_profit - 1) < -0.20:
        adj("profit_decline", -0.5, f"last-3-months run-rate {l.last3m_net_profit * 4 / l.ttm_net_profit - 1:+.0%} vs TTM")
    if (l.google_organic_share or 0) > 0.70:
        adj("single_traffic_source_google", -0.75, f"{l.google_organic_share:.0%} of traffic from Google organic")
    elif (l.google_organic_share or 0) >= 0.50:
        adj("google_dependence", -0.5, f"{l.google_organic_share:.0%} of traffic from Google organic (50-70%)")
    if l.type in PLATFORM_TYPES:
        adj("platform_dependency", -0.5, "revenue mediated by a single platform")
    if l.monthly_churn is not None:
        if l.monthly_churn > 0.08:
            adj("high_churn", -0.75, f"monthly churn {l.monthly_churn:.1%} > 8%")
        elif l.monthly_churn >= 0.04:
            adj("high_churn", -0.25, f"monthly churn {l.monthly_churn:.1%} (4-8%)")
        elif l.monthly_churn < 0.03:
            adj("low_churn", 0.25, f"monthly churn {l.monthly_churn:.1%} < 3%")
    if l.owner_hours_week > 15:
        adj("owner_hours", -0.5, f"{l.owner_hours_week:g} h/week owner time (also deducted from SDE)")
    if l.top_customer_share is not None and 0.20 < l.top_customer_share <= 0.40:
        adj("customer_concentration", -0.5, f"top customer {l.top_customer_share:.0%} of revenue")
    if (l.recurring_share or 0) >= 0.8 and (l.processor_history_months or 0) >= 12:
        adj("recurring_revenue", 0.5, f"{l.recurring_share:.0%} recurring with {l.processor_history_months:g} months processor history")
    if (l.api_cost_share or 0) > 0.15:
        adj("ai_api_cost_exposure", -0.5, f"API costs {l.api_cost_share:.0%} of revenue")
    if l.financials_verifiable is None:
        r.warnings.append("Verifiability of financials unknown: no bid until read-only processor + bank access is granted.")

    cap = min(seg["p75"], MAX_BID_MULTIPLE)
    raw = r.base_multiple + turns
    r.multiple = round(min(max(raw, 0.8), cap), 2)
    if raw > cap:
        why = (f"capped at buyer policy {MAX_BID_MULTIPLE}x" if cap == MAX_BID_MULTIPLE
               else f"capped at {TYPE_SEGMENT[l.type]} p75 {cap}x")
        r.adjustments.append(("cap", round(cap - raw, 2), why))
    if raw < 0.8:
        r.adjustments.append(("floor", round(0.8 - raw, 2), "floored at 0.8x"))
    r.max_bid = 0.0 if r.fatal else round(r.multiple * r.sde_conservative, -2)
    if l.ttm_net_profit > 0:
        r.asking_multiple = round(l.asking_price / l.ttm_net_profit, 2)
    if r.sde_conservative > 0:
        r.payback_months_at_ask = round(l.asking_price / (r.sde_conservative / 12), 1)
        if r.max_bid:
            r.payback_months_at_bid = round(r.max_bid / (r.sde_conservative / 12), 1)
    hurdle = payback_hurdle(l.asking_price)
    if r.fatal:
        r.verdict = "NO BID — " + "; ".join(r.fatal)
    elif l.financials_verifiable is None:
        r.verdict = (f"{UNVERIFIED_VERDICT} (indicative max bid ${r.max_bid:,.0f} only if the figures verify; "
                     f"asking ${l.asking_price:,.0f})")
    elif l.asking_price <= r.max_bid:
        r.verdict = f"ASK WITHIN MAX BID — proceed to due diligence (payback at ask {r.payback_months_at_ask} months, hurdle {hurdle})"
    else:
        gap = l.asking_price / r.max_bid - 1 if r.max_bid else float("inf")
        r.verdict = (f"ASK {gap:.0%} ABOVE MAX BID (${r.max_bid:,.0f}) — only worth pursuing if seller accepts ≤ max bid "
                     f"with 15–30% holdback")
    if r.payback_months_at_ask and r.payback_months_at_ask > hurdle and not r.fatal:
        r.warnings.append(f"Payback at asking price {r.payback_months_at_ask} months exceeds the {hurdle}-month hurdle.")
    if l.processor_history_months is None and l.type in RECURRING_TYPES:
        r.warnings.append("Processor (Stripe/Paddle) history length unknown.")
    r.dd = dd_plan(l)
    return r


def dd_plan(l: Listing) -> list[dict]:
    type_only = {"chrome_web_store": {"extension"}, "chrome_transfer": {"extension"}, "wporg_stats": {"wp_plugin"},
                 "churn_cohorts": RECURRING_TYPES, "code_audit": RECURRING_TYPES,
                 "traffic_ga4": None, "search_console": {"content", "affiliate", "amazon_associates", "saas", "ecommerce",
                                                          "subscription", "digital_product", "application"}}
    out = []
    for item in FACTORS["dd_checklist"]:
        allowed = type_only.get(item["id"])
        if allowed is not None and l.type not in allowed:
            continue
        out.append(item)
    return out


def report_md(r: Result) -> str:
    l = r.listing
    lines = [f"# Acquisition screen: {l.name}", "",
             f"{l.url}  " if l.url else "", f"Type: **{l.type}** · Asking **${l.asking_price:,.0f}** · "
             f"Seller-reported TTM net profit ${l.ttm_net_profit:,.0f} (label: third_party until verified)", "",
             f"## Verdict\n**{r.verdict}**", "",
             "| | |", "|---|---|",
             f"| Normalised SDE (TTM) | ${r.sde_ttm:,.0f} |", f"| Conservative SDE (min of TTM, 4× last 3 months) | ${r.sde_conservative:,.0f} |",
             f"| Adjusted multiple | {r.multiple}x (cap: min of type p75, buyer policy {MAX_BID_MULTIPLE}x) |",
             f"| Max bid | ${r.max_bid:,.0f} |",
             f"| Asking / claimed TTM profit | {r.asking_multiple}x |",
             f"| Payback at ask / at max bid | {r.payback_months_at_ask} / {r.payback_months_at_bid} months |", "",
             "## Multiple build-up"] + [f"- `{a}` {t:+.2f}: {w}" for a, t, w in r.adjustments]
    if r.fatal:
        lines += ["", "## Fatal flags"] + [f"- {x}" for x in r.fatal]
    if r.screening_flags:
        lines += ["", "## Listing red flags"] + [f"- {x}" for x in r.screening_flags]
    if r.warnings:
        lines += ["", "## Warnings"] + [f"- {x}" for x in r.warnings]
    lines += ["", "## Due-diligence plan (verify before any offer)"]
    for d in r.dd:
        lines.append(f"- [ ] **{d['category']} — {d['id']}**: {d['verification_method']}")
    lines += ["", "_Multiples: Empire Flippers sold listings 2023–2026 (list price at sale, observed via public API) — "
              "see data/valuation_factors.json for sources. Risk adjustments are estimated. Price band is chosen from the "
              "buyer's indicative value (type median x conservative SDE), not the ask. The multiple is capped at the "
              f"lower of the type p75 and the buyer policy cap of {MAX_BID_MULTIPLE}x (a 30-month payback). This is a screening "
              "tool, not an appraisal; no offer should be made without the DD items above._"]
    return "\n".join(x for x in lines if x is not None)
