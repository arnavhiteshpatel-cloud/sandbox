"""Join Card Kingdom's published buylist with Mana Pool's lowest near-mint asks and price each opportunity.

Pure functions only (no I/O), so everything here is unit-tested. Prices are USD floats.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass

# Mana Pool promo types that mean a foil SKU on Card Kingdom may not be the same physical finish as Mana Pool's
# generic "foil" price for that Scryfall ID (e.g. raised foil vs plain foil share one ID). Such foils are skipped.
AMBIGUOUS_FOIL_PROMOS = {"raisedfoil", "galaxyfoil", "surgefoil", "textured", "serialized", "confettifoil",
                         "halofoil", "stepandcompleat", "fracturefoil", "neonink", "oilslick", "doublerainbow",
                         "embossed", "manafoil", "rainbowfoil", "ripplefoil", "silverfoil", "firstplacefoil"}
AMBIGUOUS_NAME_RX = re.compile(r"raised|galaxy|surge|textured|serial|confetti|halo|step-and|fracture|neon|oil slick|"
                               r"double rainbow|ripple|rainbow foil|mana foil|silver foil|oversized", re.I)


@dataclass(frozen=True)
class Costs:
    sales_tax_rate: float = 0.07          # tax charged on marketplace purchases
    buy_ship_per_card: float = 0.30       # inbound shipping share per card (depends on seller consolidation)
    buy_fee_rate: float = 0.0             # marketplace buyer fee, if any
    sell_ship_per_card: float = 0.20      # postage + packaging share per card to Card Kingdom
    downgrade_share: float = 0.20         # share of cards CK grades below NM
    downgrade_factor: float = 0.85        # payout multiplier for a downgraded card (EX)
    payout_fee_rate: float = 0.0          # e.g. PayPal fee on the payout, if any

    def expected_payout(self, ck_buy: float) -> float:
        g = (1 - self.downgrade_share) + self.downgrade_share * self.downgrade_factor
        return ck_buy * g * (1 - self.payout_fee_rate)

    def landed_cost(self, ask: float) -> float:
        return ask * (1 + self.sales_tax_rate + self.buy_fee_rate) + self.buy_ship_per_card + self.sell_ship_per_card

    def net(self, ck_buy: float, ask: float) -> float:
        return self.expected_payout(ck_buy) - self.landed_cost(ask)


@dataclass(frozen=True)
class Rules:
    max_ck_buy: float = 100.0      # skip expensive cards (condition disputes cost more)
    min_ck_buy: float = 1.0
    min_net: float = 1.00          # minimum expected net per card after all costs
    min_margin: float = 0.15       # minimum net / landed cost
    min_ck_qty: int = 1
    min_ask_qty: int = 1


@dataclass
class Opportunity:
    key: str                # stable id: scryfall_id|finish
    name: str
    edition: str
    variation: str
    finish: str             # normal | foil | etched
    ck_buy: float
    ck_qty: int
    ask_nm: float
    ask_qty: int
    net: float
    margin: float
    ck_url: str
    mp_url: str

    def as_dict(self):
        return asdict(self)


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def finish_of(ck_row: dict) -> str:
    if "etched" in (ck_row.get("variation") or "").lower():
        return "etched"
    return "foil" if str(ck_row.get("is_foil")).lower() == "true" else "normal"


def nm_ask(mp_row: dict, finish: str):
    field = {"normal": "price_cents_nm", "foil": "price_cents_nm_foil", "etched": "price_cents_nm_etched"}[finish]
    v = mp_row.get(field)
    return None if v in (None, 0) else v / 100.0


def ambiguous(ck_row: dict, mp_row: dict, finish: str) -> bool:
    """True if the two rows may describe different physical cards."""
    text = f"{ck_row.get('variation', '')} {ck_row.get('edition', '')}"
    if AMBIGUOUS_NAME_RX.search(text):
        return True
    promos = {p.lower() for p in (mp_row.get("promo_types") or [])}
    if finish != "normal" and promos & AMBIGUOUS_FOIL_PROMOS:
        return True
    if mp_row.get("is_oversized"):
        return True
    if (ck_row.get("name") or "").split(" // ")[0].strip().lower() != (mp_row.get("name") or "").split(" // ")[0].strip().lower():
        return True
    return False


def index_mana_pool(rows):
    idx = {}
    for m in rows:
        ids = m.get("scryfall_ids") or ([m["scryfall_id"]] if m.get("scryfall_id") else [])
        for sid in ids:
            # a Scryfall id that maps to two different Mana Pool cards is ambiguous: mark and skip
            idx[sid] = None if sid in idx and idx[sid] is not m else m
    return idx


def find_opportunities(ck_rows, mp_rows, costs: Costs = Costs(), rules: Rules = Rules()):
    """Return (opportunities sorted by net desc, stats dict)."""
    idx = index_mana_pool(mp_rows)
    stats = {"ck_rows": len(ck_rows), "mp_rows": len(mp_rows), "ck_buying": 0, "matched": 0, "ambiguous": 0,
             "no_nm_ask": 0, "qualifying": 0}
    out = []
    for c in ck_rows:
        qty = int(c.get("qty_buying") or 0)
        buy = _f(c.get("price_buy"))
        if qty < rules.min_ck_qty or not (rules.min_ck_buy <= buy < rules.max_ck_buy):
            continue
        stats["ck_buying"] += 1
        m = idx.get(c.get("scryfall_id"))
        if m is None:
            continue
        stats["matched"] += 1
        fin = finish_of(c)
        if ambiguous(c, m, fin):
            stats["ambiguous"] += 1
            continue
        ask = nm_ask(m, fin)
        if ask is None:
            stats["no_nm_ask"] += 1
            continue
        ask_qty = int(m.get("available_quantity") or 0)
        if ask_qty < rules.min_ask_qty:
            continue
        net = costs.net(buy, ask)
        landed = costs.landed_cost(ask)
        margin = net / landed if landed > 0 else 0.0
        if net < rules.min_net or margin < rules.min_margin:
            continue
        out.append(Opportunity(key=f"{c.get('scryfall_id')}|{fin}", name=c.get("name", ""), edition=c.get("edition", ""),
                               variation=c.get("variation", ""), finish=fin, ck_buy=round(buy, 2), ck_qty=qty,
                               ask_nm=round(ask, 2), ask_qty=ask_qty, net=round(net, 2), margin=round(margin, 3),
                               ck_url="https://www.cardkingdom.com/" + str(c.get("url", "")).lstrip("/"),
                               mp_url=str(m.get("url") or "")))
    out.sort(key=lambda o: (-o.net, o.key))
    stats["qualifying"] = len(out)
    return out, stats


def plan_basket(opps, budget: float, copies: int = 2):
    """Greedy basket under a cash budget: best net per dollar first, at most `copies` of a printing and never more
    than Card Kingdom is buying. Returns (lines, totals). Inbound shipping is already inside each line's net."""
    lines, spent = [], 0.0
    for o in sorted(opps, key=lambda o: (-(o.net / max(o.ask_nm, 0.01)), o.key)):
        n = min(copies, o.ck_qty, o.ask_qty)
        while n > 0 and spent + n * o.ask_nm > budget:
            n -= 1
        if n <= 0:
            continue
        lines.append({"key": o.key, "name": o.name, "edition": o.edition, "finish": o.finish, "qty": n,
                      "ask_nm": o.ask_nm, "ck_buy": o.ck_buy, "net_each": o.net, "mp_url": o.mp_url, "ck_url": o.ck_url})
        spent += n * o.ask_nm
    totals = {"cards": sum(l["qty"] for l in lines), "spend_at_ask": round(spent, 2),
              "expected_net": round(sum(l["qty"] * l["net_each"] for l in lines), 2), "printings": len(lines)}
    return lines, totals
