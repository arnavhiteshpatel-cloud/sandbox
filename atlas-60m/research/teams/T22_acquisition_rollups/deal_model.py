"""T22 deal model: SBA 7(a) acquisition math, roll-up, search-fund and dilution scenarios.
All inputs are labelled assumptions (grade E) unless tied to a source id in REPORT.md.
Run: python3 -I deal_model.py
"""
def pmt(rate, years, pv):
    r = rate/12; n = years*12
    return pv*r/(1-(1+r)**-n)*12

PRIME = 0.07          # T22-S020 (Dec 2026)
SBA_RATE = PRIME+0.0275  # E: typical spread; cap is prime+3% for >$350k (T22-S021)

def sba_deal(name, sde, multiple, owner_pay, wc, fees_pct=0.04, standby_pct=0.05, extra_seller_note=0.0, seller_rate=0.07, seller_yrs=5):
    price = sde*multiple
    project = price + wc + price*fees_pct
    equity = 0.10*project                 # T22-S008: 10% min, Initial Acquisition
    seller_standby = standby_pct*project   # max half of injection, full standby life of loan
    buyer_cash = equity - seller_standby
    loan = project - equity - extra_seller_note
    ds_sba = pmt(SBA_RATE, 10, loan)
    ds_seller = pmt(seller_rate, seller_yrs, extra_seller_note) if extra_seller_note else 0
    ebitda = sde - owner_pay              # lender charges reasonable owner comp
    dsc = ebitda/(ds_sba+ds_seller)
    free_cf = ebitda - ds_sba - ds_seller - 0.25*max(0, ebitda - 0.5*ds_sba)  # rough tax
    return dict(name=name, sde=sde, price=round(price), project=round(project), buyer_cash=round(buyer_cash),
                seller_standby=round(seller_standby), sba_loan=round(loan), annual_debt_service=round(ds_sba+ds_seller),
                ebitda_after_owner_pay=round(ebitda), DSC=round(dsc,2), approx_free_cash_after_tax=round(free_cf),
                owner_total_take_yr1=round(owner_pay+free_cf))

print("== Single SBA acquisitions ==")
for d in [
    sba_deal("Tiny route biz (no SBA logic; illustrative)", 60_000, 2.0, 40_000, 5_000, standby_pct=0.05),
    sba_deal("Sub-$1M median (BizBuySell <$1M: SDE $123k @2.3x)", 123_000, 2.30, 60_000, 25_000),
    sba_deal("Service median (SDE $157k @2.5x)", 157_000, 2.5, 70_000, 30_000),
    sba_deal("Target platform (SDE $400k @3.0x)", 400_000, 3.0, 110_000, 100_000),
    sba_deal("Target platform (SDE $400k @3.5x)", 400_000, 3.5, 110_000, 100_000),
    sba_deal("Larger (SDE $900k @3.7x, QoE)", 900_000, 3.7, 150_000, 200_000),
]:
    print(d)

print("\n== Roll-up: platform + add-ons (Business Expansion DSC 1.15, equity waivable) ==")
# Assumptions (E): platform EBITDA $290k (SDE 400k - GM salary 110k). Add-ons: EBITDA 150k each bought at 3.5x EBITDA,
# synergy +20% EBITDA on add-ons (route density, shared dispatch/admin), organic growth 6%/yr (Rollins organic 6.9% T22-S013).
ebitda=290_000; debt=1_300_000; equity_in=130_000
for yr in range(1,11):
    ebitda*=1.06
    if yr in (2,3,4,5,6,7):
        add=150_000; price=add*3.5; debt+=price*0.9; equity_in+=0  # 10% from company cash
        ebitda+=add*1.2
        debt+= -0  # company cash funds 10%
    # pay down debt with ~ (ebitda - interest - tax - capex)*share
    interest=debt*SBA_RATE
    principal=min(debt, max(0,(ebitda-interest)*0.55))
    debt-=principal
    print(f"yr{yr}: EBITDA ${ebitda:,.0f}  debt ${debt:,.0f}")
for mult in (4.0,6.0,8.0):
    ev=ebitda*mult; eq=ev-debt
    print(f"Exit at {mult}x EBITDA: EV ${ev:,.0f}, equity ${eq:,.0f}; founder @100% ${eq:,.0f}, @70% ${eq*0.7:,.0f}")

print("\n== Search-fund economics to searcher (Yale T22-S004 framing) ==")
for eq_inv, moic, share in [(5e6,1.6,0.25),(5e6,3.0,0.25),(10e6,3.0,0.25),(10e6,4.75,0.25)]:
    gain=(moic-1)*eq_inv*share
    print(f"equity ${eq_inv/1e6:.0f}M, MOIC {moic}x, searcher {share:.0%}: ~${gain/1e6:.2f}M (pre-tax, ignoring prefs)")

print("\n== Independent-sponsor style split (E) ==")
# Investor 1.0x return of capital + 8% pref, then sponsor 20% promote; sponsor also co-invests 5% of equity
def sponsor(eq, moic, years, pref=0.08, promote=0.20, co=0.05):
    proceeds=eq*moic; inv=eq*(1-co); spons=eq*co
    hurdle=inv*(1+pref)**years
    inv_take = min(proceeds*(1-co), hurdle) ; rem=proceeds*(1-co)-inv_take
    spons_take = proceeds*co + rem*promote ; inv_take += rem*(1-promote)
    return round(spons_take), round(inv_take)
for m in (1.5,3.0,5.0):
    print(f"$3M equity, {m}x over 6 yrs -> sponsor, investors:", sponsor(3e6,m,6))

print("\n== Compounding needed to reach $60M by age 50 ==")
for start_age, start_eq in [(24,100_000),(26,250_000),(30,1_000_000)]:
    yrs=50-start_age
    need=(60e6/start_eq)**(1/yrs)-1
    print(f"start age {start_age} with ${start_eq:,}: required after-tax CAGR {need:.1%} over {yrs} yrs")
for irr in (0.15,0.20,0.25,0.30):
    print(f"$100k at 24 compounding {irr:.0%}: ${100_000*(1+irr)**26/1e6:.1f}M at 50")
