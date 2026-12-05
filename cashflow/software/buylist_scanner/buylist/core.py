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
# Treatments named in Card Kingdom's *variation* text that Mana Pool may file under the plain printing's ID.
# (Matched against the variation only: set names such as "Kamigawa: Neon Dynasty" must not trigger it.)
AMBIGUOUS_VARIATION_RX = re.compile(r"raised|galaxy|surge|textured|serial|confetti|halo foil|step-and|fracture foil|"
                                    r"neon ink|oil slick|double rainbow|ripple|rainbow foil|mana foil|silver foil|"
                                    r"oversize", re.I)
# Card Kingdom editions whose SKUs carry another printing's Scryfall ID (reprints and gold-bordered copies).
# Compared only when Mana Pool's row is from the matching set family.
EDITION_FAMILIES = [(re.compile(r"mystery booster|\bthe list\b", re.I), ("plst", "mb1", "mb2", "pmb")),
                    (re.compile(r"world championship|not tournament legal", re.I), ("wc", "ptc")),
                    (re.compile(r"oversize", re.I), ())]


STAGE_A_BAND = (1.0, 100.0)   # CK buy prices the Stage A test watches, whatever the trading rules say


@dataclass(frozen=True)
class Costs:
    sales_tax_rate: float = 0.07          # tax charged on marketplace purchases (0 if you hold a resale certificate)
    buy_ship_per_card: float = 1.35       # Mana Pool charges $1.35 per seller package under $60. The basket buys one
    #                                       copy per printing, so assume one card per package until your own cart
    #                                       shows otherwise (then use: cart shipping / cards).
    buy_fee_rate: float = 0.042           # Mana Pool singles buyer fee (its low_price excludes it)
    sell_ship_per_card: float = 0.20      # postage + packaging share per card to Card Kingdom
    downgrade_share: float = 0.20         # share of cards CK grades below NM
    downgrade_factor: float = 0.80        # CK pays this share of the NM price for an EX non-foil (CK terms)
    downgrade_factor_foil: float = 0.75   # ... and this share for an EX foil or etched card
    payout_fee_rate: float = 0.0          # e.g. PayPal fee on the payout, if any

    def expected_payout(self, ck_buy: float, foil: bool = False) -> float:
        f = self.downgrade_factor_foil if foil else self.downgrade_factor
        g = (1 - self.downgrade_share) + self.downgrade_share * f
        return ck_buy * g * (1 - self.payout_fee_rate)

    def landed_cost(self, ask: float) -> float:
        return ask * (1 + self.sales_tax_rate + self.buy_fee_rate) + self.buy_ship_per_card + self.sell_ship_per_card

    def net(self, ck_buy: float, ask: float, foil: bool = False) -> float:
        return self.expected_payout(ck_buy, foil) - self.landed_cost(ask)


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
    key: str                # stable id: scryfall_id|finish|language
    name: str
    edition: str
    variation: str
    finish: str             # normal | foil | etched
    ck_buy: float
    ck_qty: int
    ask_nm: float           # lowest NM ask in the same language and finish, before buyer fee
    ask_qty: int
    net: float
    margin: float
    ck_url: str
    mp_url: str
    language: str = "EN"
    qualifies: bool = True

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


FINISH_CODE = {"normal": "NF", "foil": "FO", "etched": "EF"}
# Card Kingdom marks non-English printings in the edition or variation text. Anything unmarked is English.
# None means "can't be told reliably": the row is skipped as ambiguous.
CK_LANG = [(re.compile(r"\bnon-english\b|\bquenya\b|\belven\b|\bdwarven\b|\bklingon\b|\bchinese\b|\barabic\b|"
                       r"\bhebrew\b|\blatin\b|\bsanskrit\b|\bancient greek\b", re.I), None),
           (re.compile(r"\bJPN\b|\bjapanese\b", re.I), "JA"), (re.compile(r"\bphyrexian\b", re.I), "PH"),
           (re.compile(r"\bitalian\b", re.I), "IT"), (re.compile(r"\bgerman\b", re.I), "DE"),
           (re.compile(r"\bfrench\b", re.I), "FR"), (re.compile(r"\bportuguese\b", re.I), "PT"),
           (re.compile(r"\bspanish\b", re.I), "ES"), (re.compile(r"\bkorean\b", re.I), "KO"),
           (re.compile(r"\brussian\b", re.I), "RU")]
VARIANT_FIELDS = ("product_id", "name", "set_code", "scryfall_id", "scryfall_ids", "language_id", "finish_id",
                  "low_price", "available_quantity", "url", "promo_types", "is_oversized")


def ck_language(ck_row: dict):
    """Mana Pool language code for a Card Kingdom row, or None if it cannot be told reliably."""
    text = f"{ck_row.get('edition', '')} {ck_row.get('variation', '')}"
    for rx, code in CK_LANG:
        if rx.search(text):
            return code
    return "EN"


def nm_ask(variant: dict):
    """Lowest near-mint price in dollars, before Mana Pool's buyer fee (low_price excludes it)."""
    v = variant.get("low_price")
    return None if not v else v / 100.0


def ambiguous(ck_row: dict, mp_row: dict, finish: str) -> bool:
    """True if the two rows may describe different physical cards."""
    if AMBIGUOUS_VARIATION_RX.search(ck_row.get("variation") or ""):
        return True
    edition, set_code = ck_row.get("edition") or "", (mp_row.get("set_code") or "").lower()
    for rx, families in EDITION_FAMILIES:
        if rx.search(edition) and not (families and set_code.startswith(families)):
            return True
    promos = {p.lower() for p in (mp_row.get("promo_types") or [])}
    if finish != "normal" and promos & AMBIGUOUS_FOIL_PROMOS:
        return True
    if mp_row.get("is_oversized"):
        return True
    if (ck_row.get("name") or "").split(" // ")[0].strip().lower() != (mp_row.get("name") or "").split(" // ")[0].strip().lower():
        return True
    return False


def ck_key(ck_row: dict):
    """(scryfall_id, Mana Pool finish code, language code or None) for a Card Kingdom row."""
    return (ck_row.get("scryfall_id"), FINISH_CODE[finish_of(ck_row)], ck_language(ck_row))


class CardKingdomList:
    """Card Kingdom rows Card Kingdom is buying, plus a count of *all* rows per (Scryfall id, finish, language).

    Card Kingdom sometimes gives two different physical cards one Scryfall id (e.g. SDCC 2013 vs 2014 promos, The
    List reprints). A key held by more than one CK row is ambiguous and never compared. Built row by row so the
    full price list never has to be kept in memory."""

    KEEP = ("scryfall_id", "name", "edition", "variation", "is_foil", "price_buy", "qty_buying", "url")

    def __init__(self):
        self.rows, self.key_counts, self.total, self.sample = [], {}, 0, []

    def add(self, r: dict):
        self.total += 1
        if len(self.sample) < 200:
            self.sample.append(r)
        if not r.get("scryfall_id"):
            return
        k = ck_key(r)
        self.key_counts[k] = self.key_counts.get(k, 0) + 1
        try:
            buying = int(r.get("qty_buying") or 0) > 0
        except (TypeError, ValueError):
            buying = False
        if buying:
            self.rows.append({f: r.get(f) for f in self.KEEP})

    @classmethod
    def build(cls, rows):
        c = cls()
        for r in rows:
            c.add(r)
        return c


class VariantIndex:
    """Near-mint Mana Pool singles keyed by (scryfall_id, finish code, language code).

    Built one row at a time so the 300 MB export never has to be held as Python objects. Rows for other conditions
    are counted and their Scryfall ids remembered (so 'matched' means Mana Pool lists the printing at all), then
    dropped. A key claimed by two different Mana Pool rows is marked None and skipped."""

    def __init__(self):
        self.idx, self.sids, self.rows, self.sample, self.nm_rows = {}, set(), 0, [], 0

    def add(self, r: dict):
        self.rows += 1
        if len(self.sample) < 200:
            self.sample.append(r)
        if r.get("product_type", "mtg_single") != "mtg_single":
            return
        ids = r.get("scryfall_ids") or ([r["scryfall_id"]] if r.get("scryfall_id") else [])
        self.sids.update(ids)
        if r.get("condition_id") != "NM" or not r.get("low_price"):
            return
        self.nm_rows += 1
        slim = {k: r.get(k) for k in VARIANT_FIELDS}
        for sid in ids:
            key = (sid, r.get("finish_id"), r.get("language_id"))
            # Mana Pool has one row per product+language+condition+finish, so a second row for the same key is a
            # different card sharing that Scryfall id (tokens, double-faced combos): ambiguous, never compare.
            self.idx[key] = slim if key not in self.idx else None

    @classmethod
    def build(cls, rows):
        v = cls()
        for r in rows:
            v.add(r)
        return v


def find_opportunities(ck, mp, costs: Costs = Costs(), rules: Rules = Rules(), watch_floor=None):
    """Join Card Kingdom (a CardKingdomList or a list of rows) with Mana Pool (a VariantIndex or an iterable of
    /prices/variants rows).

    Returns (opportunities, stats, watch):
      - opportunities: priced matches passing every rule, best net first;
      - watch: every unambiguous priced match with net >= watch_floor, whether or not it passes min_net/min_margin
        (each flagged with .qualifies). The Stage A test uses these so changing the rules doesn't change the test.
        With watch_floor=None, watch is the opportunities list."""
    ckl = ck if isinstance(ck, CardKingdomList) else CardKingdomList.build(ck)
    vx = mp if isinstance(mp, VariantIndex) else VariantIndex.build(mp)
    stats = {"ck_rows": ckl.total, "mp_rows": vx.rows, "ck_buying": 0, "matched": 0, "ambiguous": 0,
             "no_nm_ask": 0, "qualifying": 0}
    out, watch, seen = [], [], set()
    for c in ckl.rows:
        qty = int(c.get("qty_buying") or 0)
        buy = _f(c.get("price_buy"))
        in_rules = qty >= rules.min_ck_qty and rules.min_ck_buy <= buy < rules.max_ck_buy
        # Stage A watches a fixed band ($1-$100 CK price, any quantity) so that tuning the trading rules can't
        # change the test.
        in_band = qty >= 1 and STAGE_A_BAND[0] <= buy < STAGE_A_BAND[1]
        if not (in_rules or (watch_floor is not None and in_band)):
            continue
        stats["ck_buying"] += 1
        sid = c.get("scryfall_id")
        if sid not in vx.sids:
            continue
        stats["matched"] += 1
        fin, lang = finish_of(c), ck_language(c)
        key = (sid, FINISH_CODE[fin], lang)
        if lang is None or ckl.key_counts.get(key, 0) > 1:
            stats["ambiguous"] += 1
            continue
        m = vx.idx.get(key, False)
        if m is None:
            stats["ambiguous"] += 1
            continue
        if m is False:
            stats["no_nm_ask"] += 1
            continue
        if ambiguous(c, m, fin):
            stats["ambiguous"] += 1
            continue
        ask = nm_ask(m)
        ask_qty = int(m.get("available_quantity") or 0)
        if ask is None or ask_qty < 1:
            stats["no_nm_ask"] += 1
            continue
        in_rules = in_rules and ask_qty >= rules.min_ask_qty
        k = f"{sid}|{fin}|{lang}"
        if k in seen:
            continue
        seen.add(k)
        net = costs.net(buy, ask, foil=fin != "normal")
        landed = costs.landed_cost(ask)
        margin = net / landed if landed > 0 else 0.0
        ok = in_rules and net >= rules.min_net and margin >= rules.min_margin
        watched = watch_floor is not None and in_band and net >= watch_floor
        if not ok and not watched:
            continue
        o = Opportunity(key=k, name=c.get("name", ""), edition=c.get("edition", ""),
                        variation=c.get("variation", ""), finish=fin, ck_buy=round(buy, 2), ck_qty=qty,
                        ask_nm=round(ask, 2), ask_qty=ask_qty, net=round(net, 2), margin=round(margin, 3),
                        ck_url="https://www.cardkingdom.com/" + str(c.get("url", "")).lstrip("/"),
                        mp_url=str(m.get("url") or ""), language=lang, qualifies=ok)
        if ok:
            out.append(o)
        if watched:
            watch.append(o)
    out.sort(key=lambda o: (-o.net, o.key))
    watch.sort(key=lambda o: (-o.net, o.key))
    stats["qualifying"] = len(out)
    return out, stats, (watch if watch_floor is not None else out)


def plan_basket(opps, budget: float, copies: int = 1, costs: Costs = Costs()):
    """Greedy basket under a cash budget, best net per dollar first. Each card is charged at what checkout really
    costs: ask x (1 + sales tax + buyer fee) + inbound shipping share. At most `copies` of a printing (the feed
    quotes only the lowest ask, so further copies may cost more), never more than Card Kingdom is buying."""
    unit_cash = lambda o: o.ask_nm * (1 + costs.sales_tax_rate + costs.buy_fee_rate) + costs.buy_ship_per_card
    lines, cash, at_ask = [], 0.0, 0.0
    for o in sorted(opps, key=lambda o: (-(o.net / max(unit_cash(o), 0.01)), o.key)):
        n = min(copies, o.ck_qty, o.ask_qty)
        while n > 0 and cash + n * unit_cash(o) > budget + 1e-9:
            n -= 1
        if n <= 0:
            continue
        lines.append({"key": o.key, "name": o.name, "edition": o.edition, "finish": o.finish, "qty": n,
                      "ask_nm": o.ask_nm, "cash_each": round(unit_cash(o), 2), "ck_buy": o.ck_buy,
                      "net_each": o.net, "mp_url": o.mp_url, "ck_url": o.ck_url})
        cash += n * unit_cash(o)
        at_ask += n * o.ask_nm
    totals = {"cards": sum(l["qty"] for l in lines), "spend_at_ask": round(at_ask, 2), "cash_out": round(cash, 2),
              "expected_net": round(sum(l["qty"] * l["net_each"] for l in lines), 2), "printings": len(lines)}
    return lines, totals
