# Atlas compliance map: commercial equipment-finance brokerage (retrieved 2026-12-05)

This is not legal advice. Labels follow EVIDENCE_STANDARD.md:
- **observed**: we read the statute or regulation text on an official site.
- **third_party**: taken from compliance-vendor summaries, mainly https://valhallacrm.com/resources/commercial-financing-disclosure-laws (page says it was checked 2026-11-26) and https://fourcornerholdings.com/blog/commercial-financing-disclosure-laws.

Several official sites blocked automated fetches: leginfo.legislature.ca.gov, dfpi.ca.gov, dfi.utah.gov, osbckansas.org, Justia and cga.ct.gov all returned 403 or reset the connection. The web-search budget also ran out mid-task. Those rows are third_party and need verification.

## The key finding for an equipment broker
Several "commercial financing disclosure" laws **exempt leases and purchase-money obligations**, and those two cover most equipment deals.
- **Florida** (observed): exempt.
- **Missouri** (observed): exempt.
- **New York** (observed): exempts only UCC 2A **true leases**. An **EFA/loan up to $2.5M is covered**, and NY defines "provider" to include "a person who solicits and presents specific offers of commercial financing on behalf of a third party", which covers a broker.
- **Laws limited to sales-based financing (MCA)**: Virginia, Connecticut, Texas and Louisiana. They matter to Atlas only if it also brokers working capital or MCA. Several funders cross-sell working capital: PEAC, Kapitus, Channel and BriteCap.

## State table
| State | Law | Effective | Threshold | Equipment leases / EFAs in scope? | Broker duties / registration | Label + source |
|---|---|---|---|---|---|---|
| CA | Fin. Code §22800-22807; 10 CCR §900 et seq. (SB 1235); SB 362 (APR in quotes, 2026) | Regs 2022-12-09 | ≤$500K | **Unknown.** We could not fetch the statute (403). Commonly reported to include lease financing; verify. | Disclosure duty falls on "providers". **AB 2116 (2026)** reportedly requires a state license for providers **and brokers** from **2028-07-01**. **Highest-priority item to verify.** | third_party (Valhalla) |
| CA | California Financing Law (CFL) | n/a | n/a | Loans and EFAs; true leases are usually outside CFL | Funders ask brokers for a CA lender license: Amur's partner application asks "Do you do business in California? Do you have a California Lender's License?" SLIM's footer reads "Loans made or arranged pursuant to a California Financing Law license". Statute text not fetched. | observed (funder pages); statute unknown |
| NY | Fin. Serv. Law §§801-812; 23 NYCRR 600 | 2023-08-01 | ≤$2.5M (§802(g)) | True leases exempt (§802(e)). EFAs and closed-end loans covered. | A broker is a "provider" when it solicits and presents specific offers (§801(h)). Per Valhalla, 23 NYCRR 600.21 lets a broker pass on the funder's disclosure unaltered. No registration. | observed (§801, §802 via nysenate.gov) + third_party (reg) |
| UT | Utah Code 7-27 (Commercial Financing Registration & Disclosure Act) | 2023-01-01 | ≤$1M | Not confirmed | Providers register with DFI. Brokers do not, per Valhalla. | third_party |
| VA | Va. Code §6.2-2228 to -2238 | 2022-07-01 | Sales-based ≤$500K | No, sales-based financing only | Providers **and brokers** of sales-based financing register with the SCC | third_party (chapter page fetched but not parsed in detail) |
| GA | O.C.G.A. §10-1-393.18 (SB 90) | 2024-01-01 | ≤$500K | Not confirmed | Providers disclose. Brokers may not charge advance fees or make false statements. No registration. | third_party |
| FL | Fla. Stat. §559.961-559.9615 | 2024-01-01 | ≤$500K | **No**: §559.9612 exempts leases and purchase-money obligations, plus vendor financing of goods the provider manufactures or distributes | "Broker" is defined (§559.9611(3)) and advance fees are defined. No registration. | observed |
| CT | Conn. Gen. Stat. §36a-861 to -872 (P.A. 23-201) | 2024-07-01 | ≤$250K | Sales-based financing focus | Providers **and brokers** register with the Banking Dept. | third_party |
| KS | K.S.A. 75-783 to 75-787 (SB 345) | 2024-07-01 | ≤$500K | Not confirmed | Providers disclose. Brokers barred from advance fees. No registration. | third_party |
| **MO** | RSMo §427.300 "Commercial Financing Disclosure Law" | Text effective 2025-08-28 | ≤$500K | **No**: §427.300.4(4) exempts transactions secured by real property, **a lease**, or **a purchase money obligation**. Also exempts vendor financing of goods the provider manufactures or distributes, plus depository institutions and providers with ≤5 deals in 12 months. | §427.300.5: **brokers must register with the Division of Finance before doing business, renew by Jan 31 each year, and hold a $10,000 surety bond.** Employees of a registered broker are covered. Whether a broker that only places leases or PMSI EFAs must still register is ambiguous; get counsel. | observed |
| TX | Fin. Code ch. 398 (HB 700) | 2025-09-01 | Sales-based <$1M | No, sales-based only | Providers **and brokers** register with the OCCC by 2026-12-31. No low-volume exemption. | third_party |
| LA | La. R.S. 9:3137.10 (HB 470) | 2025-08-01 | n/a | Revenue-based financing only | No registration | third_party |
| VT | 8 V.S.A. §2247 (Act 142 of 2026) | 2027-07-01 | <$1M | Sales-based and factoring | Anyone who arranges deals for pay is treated as a provider and needs a license | third_party |

## Midwest specifics (owner's region)
- **Missouri** is the only Midwest state found with **broker registration plus a $10K bond** (observed). Lease and PMSI equipment deals are exempt from the disclosure rules.
- **Kansas** has disclosure duties and an advance-fee ban (third_party).
- **IL, IN, OH, MI, MN, WI, IA, NE**: we found no commercial-financing disclosure statute in the sources reviewed. Status: unknown, not confirmed absent.
- **Midwest-based funders** with broker programs: Stearns Bank (MN), Channel (MN), Amur (NE), Commercial Capital Co. (KS), Quality Equipment Finance (IN), Utica (MI). See funders.csv.

## Federal
| Topic | Finding | Label / source |
|---|---|---|
| TILA / Reg Z | 12 CFR 1026.3(a) exempts "an extension of credit primarily for a business, commercial or agricultural purpose" and credit to non-natural persons. **Risk:** sole proprietors buying mixed-use items such as pickups or mowers. Document business purpose on every application. | observed (eCFR API) |
| TCPA | 47 CFR 64.1200(a)(1)(iii) bars autodialed or prerecorded calls to **cellular numbers** without prior express consent, **including B2B cell numbers**. Small-business owners and dealer reps mostly use cell phones, so manual dialing or consented lists are needed. Every funder web form we saw (e.g., AFG) carries explicit SMS consent language. | observed |
| UDAAP | CFPB UDAAP authority is consumer-focused. Commercial brokers' exposure comes from FTC Act §5 and state laws, e.g., the CA DFPI commercial-financing UDAAP rules. Not fetched this session. | unknown, verify |
| Broker conduct traps seen in funder guides | Undisclosed dual submissions (CHB notifies them and works with the first broker to submit). Adding guarantors to "prop up" a deal is not accepted. Advance fees are banned in FL, GA and KS. Do not alter funder disclosures (NY). | observed (CHB guide) / third_party |

## Software requirements this implies
1. Determine the deal's state from the borrower's address, then route the right disclosure.
2. Flag product type (true lease / EFA / loan / sales-based) before any quote goes out.
3. Track a state registration calendar: MO broker renewal Jan 31; TX by 2026-12-31 if MCA is brokered; CT if MCA is brokered; CA 2028 license if AB 2116 is confirmed.
4. Store consent: TCPA consent records for cell numbers.
5. Keep a dual-submission log per funder.
