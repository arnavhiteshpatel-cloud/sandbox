"""T25 net-worth-at-50 Monte Carlo (evidence grade E: own model; inputs cite T25 sources).

All values are REAL 2026 dollars. Age 19 -> 50 (31 years, 2026 -> 2057).
Target "$60M nominal in 2057" = $60M / 1.025**31 = ~$27.9M real (2.5% inflation, E).
We report P(NW >= $27.9M real) [= $60M nominal] and P(NW >= $60M real) [= ~$129M nominal].

Structure per simulated life:
  yearly: income -> tax -> consumption -> savings into portfolio (stochastic real return) ; debt accrues/repaid
  plus, for ownership / venture paths, a discrete "enterprise equity at 50" draw from a bucket mixture
  (fail / small / mid / scaled / large) whose probabilities are the key, explicit assumptions.
Run:  python3 model_networth.py  (numpy only; seed fixed)
"""
import numpy as np

RNG = np.random.default_rng(25)
N = 100_000
YEARS = 31
TARGET_NOM_REAL = 60e6 / 1.025 ** 31  # ~27.9M real

def tax(inc):
    # blended effective rate (federal + IL 4.95% + payroll), E
    return np.where(inc < 100e3, 0.18, np.where(inc < 250e3, 0.28, np.where(inc < 600e3, 0.37, 0.41))) * inc

def consume(after_tax, floor):
    # lifestyle: floor + 55% of after-tax income above floor (savings rate rises with income), E
    return np.minimum(after_tax, floor + 0.55 * np.maximum(after_tax - floor, 0))

def lognorm(median, sigma, n):
    return median * np.exp(sigma * RNG.standard_normal(n))

def run_portfolio(income_by_year, debt0_by_year=None, ret_mu=0.05, ret_sd=0.16, floor=55e3, debt_rate=0.045):
    """income_by_year: array (N, YEARS) of real gross income; debt0_by_year: (N, YEARS) new debt taken each year."""
    nw_port = np.zeros(N)
    debt = np.zeros(N)
    for y in range(YEARS):
        inc = income_by_year[:, y]
        at = inc - tax(inc)
        c = consume(at, floor)
        s = at - c
        if debt0_by_year is not None:
            debt += debt0_by_year[:, y]
        debt *= (1 + debt_rate)
        pay = np.minimum(debt, np.maximum(s, 0) * 0.6)  # 60% of savings to debt while debt exists
        debt -= pay
        s -= pay
        r = np.exp(np.log(1 + ret_mu) - 0.5 * ret_sd ** 2 + ret_sd * RNG.standard_normal(N)) - 1
        nw_port = nw_port * (1 + r) + s
    return nw_port - debt

def bucket_equity(probs, n):
    """Enterprise equity at 50 (real $) by bucket; returns equity array and bucket index.
    buckets: 0 fail (0), 1 small owner-op (median 0.8M), 2 established SMB (median 3M),
             3 scaled (median 12M, sigma .7), 4 large (median 60M, sigma .8)"""
    idx = RNG.choice(5, size=n, p=probs)
    med = np.array([0, 0.8e6, 3e6, 12e6, 60e6])
    sig = np.array([0, 0.6, 0.6, 0.7, 0.8])
    eq = med[idx] * np.exp(sig[idx] * RNG.standard_normal(n))
    eq[idx == 0] = 0
    return eq, idx

def ramp(n, start_age, value_median, sigma, real_drift=0.0, end_age=50):
    out = np.zeros((n, YEARS))
    base = lognorm(value_median, sigma, n)
    for y in range(YEARS):
        age = 19 + y
        if age >= start_age:
            out[:, y] = base * (1 + real_drift) ** (age - start_age)
    return out

def owner_income_from_bucket(idx, start_age):
    """Annual owner cash income from venture bucket, ramping in after start."""
    med = np.array([0, 130e3, 350e3, 900e3, 2.5e6])
    base = med[idx] * np.exp(0.4 * RNG.standard_normal(len(idx)))
    out = np.zeros((len(idx), YEARS))
    for y in range(YEARS):
        age = 19 + y
        k = age - start_age
        if k >= 0:
            out[:, y] = base * min(1.0, (k + 1) / 8)  # takes ~8 years to reach steady state
    return out

def medicine_income(n, gap_years=0, owner=False, p_md=0.56):
    """Returns income (n, YEARS), new debt (n, YEARS), is_md mask, tier.
    p_md: P(attending physician) = P(apply)0.8 x P(MD/DO acceptance incl. reapply)0.7 (E; T25-S001, S022).
    tiers | P | attending start age | employed median income (T25-S023 Doximity 2025)
      high (plastics/ortho/neurosurg/derm/rad/cards): .40 | 33 | $620k
      mid (anesth/GS/GI/EM/ENT):                       .35 | 31 | $470k
      primary/other:                                   .25 | 30 | $320k
    Real drift -0.5%/yr (Medicare -33% real 2001-25, T25-S004; Doximity real -3% vs 2017, T25-S019).
    """
    is_md = RNG.random(n) < p_md
    tier = RNG.choice(3, size=n, p=[0.40, 0.35, 0.25])
    start = np.array([33, 31, 30])[tier] + gap_years
    med_inc = np.array([620e3, 470e3, 320e3])[tier]
    base = med_inc * np.exp(0.30 * RNG.standard_normal(n))
    if owner:
        # practice ownership: median 1.2x clinical income, wide dispersion (some owners earn less), E
        base = base * np.exp(np.log(1.2) + 0.35 * RNG.standard_normal(n))
    inc = np.zeros((n, YEARS)); debt = np.zeros((n, YEARS))
    # fallback for non-MD: generic professional career from 23, median $85k rising 2%/yr real to cap
    fb = lognorm(85e3, 0.35, n)
    burn = RNG.random(n) < 0.15  # 15% go to 0.8 FTE after 45 (burnout; T25-S023/S024), E
    for y in range(YEARS):
        age = 19 + y
        md_inc = np.where(age < 22 + gap_years, 8e3,
                 np.where(age < 26 + gap_years, 0,
                 np.where(age < start, 72e3, base * (0.995 ** np.maximum(age - start, 0)))))
        md_inc = np.where((age >= 45) & burn & (age >= start), md_inc * 0.8, md_inc)
        nonmd = np.where(age < 23, 8e3, fb * np.minimum(1.02 ** (age - 23), 1.8))
        inc[:, y] = np.where(is_md, md_inc, nonmd)
        # med school: ~$300k real total debt incl. private loans post-P.L.119-21 caps (T25-S017/S018/S026)
        debt[:, y] = np.where(is_md & (age >= 22 + gap_years) & (age < 26 + gap_years), 75e3, 0)
    return inc, debt, is_md, tier, start

def summarize(name, nw, notes=""):
    p10, p50, p90 = np.percentile(nw, [10, 50, 90])
    return dict(path=name, p10=p10, p50=p50, p90=p90, mean=nw.mean(),
                p_ge_5m=(nw >= 5e6).mean(), p_ge_10m=(nw >= 10e6).mean(),
                p_ge_60m_nominal=(nw >= TARGET_NOM_REAL).mean(), p_ge_60m_real=(nw >= 60e6).mean(), notes=notes)

results = []
# physician ownership equity buckets conditional on MD (practice/ASC/medspa/RE stakes); private practice share 42% and falling (T25-S003), E
PROBS_B = [0.35, 0.40, 0.17, 0.065, 0.015]

# (a) Medicine only, employed, index-fund investing
inc, debt, is_md, tier, start = medicine_income(N)
nw = run_portfolio(inc, debt)
results.append(summarize("A medicine only (employed)", nw))
results.append(summarize("A | conditional on becoming physician", nw[is_md]))
results.append(summarize("A | conditional high-pay surgical tier (plastics etc.)", nw[is_md & (tier == 0)]))

# (b) Medicine + practice ownership / ASC / aggressive investing
inc, debt, is_md, tier, start = medicine_income(N, owner=True)
nw_port = run_portfolio(inc, debt, ret_mu=0.055, ret_sd=0.20)
# enterprise equity (practice/ASC/medspa/real estate stakes) conditional on MD; E
eq, idx = bucket_equity(PROBS_B, N)
eq = np.where(is_md, eq, 0)
results.append(summarize("B medicine + ownership/ASC/aggressive investing", nw_port + eq))
results.append(summarize("B | conditional on becoming physician", (nw_port + eq)[is_md]))

# (c) Leave premed now, pure entrepreneurship
probs_c = [0.45, 0.33, 0.14, 0.065, 0.015]  # calibrated to SCF 45-54 college-educated self-employed (P>=$24M 5.2% among survivors), attempt-level ~half, x1.3 founder quality (E)
eq, idx = bucket_equity(probs_c, N)
own = owner_income_from_bucket(idx, start_age=22)
# fail bucket: after failed attempts, employed from 27 at median $95k (sales/ops skills), E
fb = ramp(N, 27, 95e3, 0.4, real_drift=0.02)
early = ramp(N, 19, 15e3, 0.5)  # student/early founder subsistence
inc = np.where(idx[:, None] == 0, np.maximum(early * (np.arange(YEARS) + 19 < 27), fb), np.maximum(own, early * (np.arange(YEARS) + 19 < 24)))
nw = run_portfolio(inc, floor=40e3) + eq
results.append(summarize("C pure entrepreneurship from 19", nw))

# (d) High-income sales career 22-28, then business at 28 (industry experience; T25-S007)
probs_d = [0.40, 0.33, 0.16, 0.085, 0.025]  # industry experience + savings + sales skill (T25-S007), E
eq, idx = bucket_equity(probs_d, N)
sales = ramp(N, 22, 110e3, 0.4, real_drift=0.04)
sales = np.where((np.arange(YEARS) + 19)[None, :] < 29, sales, 0)
own = owner_income_from_bucket(idx, start_age=28)
fb = np.where(((np.arange(YEARS) + 19)[None, :] >= 29) & (idx[:, None] == 0), ramp(N, 29, 150e3, 0.4, 0.015), 0)
inc = sales + own + fb
nw = run_portfolio(inc) + eq
results.append(summarize("D sales career then business at ~28", nw))

# (e) Dual track: test business 19-21 with gates; ~20% hit strong-signal gate -> full-time venture,
#     else continue to medicine (+ownership, 1 gap year, slightly lower P(MD) from split focus)
signal = RNG.random(N) < 0.20
inc_m, debt_m, is_md, tier, start = medicine_income(N, gap_years=1, owner=True, p_md=0.54)
nw_med = run_portfolio(inc_m, debt_m, ret_mu=0.055, ret_sd=0.20)
eqm, _ = bucket_equity(PROBS_B, N); eqm = np.where(is_md, eqm, 0)
probs_e = [0.36, 0.33, 0.17, 0.10, 0.04]  # selected on early paid traction (E)
eqv, idxv = bucket_equity(probs_e, N)
ownv = owner_income_from_bucket(idxv, start_age=21)
fbv = ramp(N, 25, 100e3, 0.4, 0.02)
incv = np.where(idxv[:, None] == 0, np.where((np.arange(YEARS) + 19)[None, :] >= 25, fbv, 15e3), np.maximum(ownv, 15e3))
nw_v = run_portfolio(incv, floor=40e3) + eqv
# non-MD fallback inside dual track: he has sales/ops skills from the test -> D-like path, 1 year later (E)
eqd, idxd = bucket_equity(probs_d, N)
salesd = ramp(N, 23, 110e3, 0.4, real_drift=0.04)
salesd = np.where((np.arange(YEARS) + 19)[None, :] < 30, salesd, 0)
ownd = owner_income_from_bucket(idxd, start_age=29)
fbd = np.where(((np.arange(YEARS) + 19)[None, :] >= 30) & (idxd[:, None] == 0), ramp(N, 30, 150e3, 0.4, 0.015), 0)
nw_dl = run_portfolio(salesd + ownd + fbd) + eqd
nw = np.where(signal, nw_v, np.where(is_md, nw_med + eqm, nw_dl))
results.append(summarize("E dual track with decision gates", nw))
results.append(summarize("E | branch: business signal passed (20%)", nw[signal]))
results.append(summarize("E | branch: medicine (signal failed, became MD)", nw[~signal & is_md]))
results.append(summarize("E | branch: no signal, no MD -> sales/business", nw[~signal & ~is_md]))

# (f) MD then healthcare entrepreneurship/PE (start ~33 after residency; fail -> back to clinical after 2y loss)
inc, debt, is_md, tier, start = medicine_income(N)
eq, idx = bucket_equity([0.50, 0.25, 0.15, 0.07, 0.03], N)
eq = np.where(is_md, eq, 0)
own = owner_income_from_bucket(idx, start_age=34)
ages = (np.arange(YEARS) + 19)[None, :]
venture_years = is_md[:, None] & (ages >= start[:, None] + 1)
inc_f = np.where(venture_years & (idx[:, None] > 0), np.maximum(own, inc * 0.5), inc)
inc_f = np.where(venture_years & (idx[:, None] == 0) & (ages < start[:, None] + 3), 0.3 * inc, inc_f)
nw = run_portfolio(inc_f, debt) + eq
results.append(summarize("F MD then healthcare venture/PE", nw))

# (g1) CRNA: BSN 22, ICU RN 22-24 ($80k), CRNA school 24-27 ($150k debt), CRNA $230k (T25-S010)
inc = np.zeros((N, YEARS)); debt = np.zeros((N, YEARS))
crna = lognorm(230e3, 0.2, N); ok = RNG.random(N) < 0.6  # P(admit & complete) E
rn = lognorm(85e3, 0.2, N)
for y in range(YEARS):
    age = 19 + y
    inc[:, y] = np.where(age < 22, 8e3, np.where(age < 24, 80e3, np.where(ok & (age < 27), 0, np.where(ok, crna, rn * 1.01 ** (age - 24)))))
    debt[:, y] = np.where(ok & (age >= 24) & (age < 27), 50e3, 0)
results.append(summarize("G1 CRNA (or PA, lower)", run_portfolio(inc, debt)))

# (g2) Finance: IB analyst -> PE/HF. P(elite finance seat from UIUC)=0.25; P(partner/PM)=0.10 of those (E)
inc = np.zeros((N, YEARS))
seat = RNG.random(N) < 0.25
partner = seat & (RNG.random(N) < 0.10)
fin = ramp(N, 22, 180e3, 0.3, real_drift=0.06)
fin = np.minimum(fin, 900e3)
gen = ramp(N, 22, 85e3, 0.35, real_drift=0.025)
inc = np.where(seat[:, None], fin, gen)
part = ramp(N, 38, 2.0e6, 0.6)
inc = np.where(partner[:, None] & ((np.arange(YEARS) + 19)[None, :] >= 38), part, inc)
carry = np.where(partner, lognorm(15e6, 1.0, N), 0)
results.append(summarize("G2 finance IB->PE/HF", run_portfolio(inc, ret_mu=0.055, ret_sd=0.18) + carry))

# (g3) Consulting MBB -> partner (P(MBB seat)=0.25, P(partner|seat)=0.15) or industry exec (E)
seat = RNG.random(N) < 0.25
partner = seat & (RNG.random(N) < 0.15)
inc = np.where(seat[:, None], np.minimum(ramp(N, 22, 120e3, 0.25, 0.07), 600e3), ramp(N, 22, 85e3, 0.35, 0.025))
inc = np.where(partner[:, None] & ((np.arange(YEARS) + 19)[None, :] >= 36), ramp(N, 36, 1.4e6, 0.4), inc)
results.append(summarize("G3 consulting -> partner/exec", run_portfolio(inc)))

if __name__ == "__main__":
    print(f"Target $60M nominal (2057) = ${TARGET_NOM_REAL/1e6:.1f}M real 2026$")
    hdr = f"{'path':58s} {'p10':>7s} {'p50':>7s} {'p90':>7s} {'mean':>7s} {'>=5M':>6s} {'>=10M':>6s} {'>=60Mnom':>8s} {'>=60Mreal':>9s}"
    print(hdr)
    for r in results:
        print(f"{r['path']:58s} {r['p10']/1e6:7.2f} {r['p50']/1e6:7.2f} {r['p90']/1e6:7.2f} {r['mean']/1e6:7.2f} "
              f"{r['p_ge_5m']:6.1%} {r['p_ge_10m']:6.1%} {r['p_ge_60m_nominal']:8.2%} {r['p_ge_60m_real']:9.2%}")
