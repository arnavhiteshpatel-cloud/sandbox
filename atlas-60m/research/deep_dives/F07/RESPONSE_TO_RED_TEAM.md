# F07 analyst response to red team

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## F07 red-team response: I accept the critique

I accepted 9 of the 11 items in full and 2 in part, and rejected none.

**The 57 certifiers serving Illinois: accepted, with one caveat.**
- I missed the NSF directory's service-location search. Re-running it today returns exactly 57 accredited certifiers who list Illinois as a service area.
- Only 4 name Illinois explicitly (Integra in Ohio, Northern Air Flow in Wisconsin, one TSS certifier, ARTEC in Indianapolis). About 49 just say "United States", including firms in California, North Carolina, Texas, India, and one marked "New England only".
- The red team's real point still holds. At least 12 Midwest firms 2–4 hours away serve Illinois, and the Indianapolis firms are closer than Chicago. Adding the 6 other certifiers based in Illinois gives about 63 in total.
- My phrase "real local gap" was wrong. Incumbents have a travel-distance disadvantage, not unserved demand, so a new entrant has to displace one.

**"UIUC already certifies its cabinets": partially accepted.**
- The cabinets are already certified every year. Campus research safety coordinates through departmental safety contacts using "qualified vendors", tracks it in a cabinet-management system with reminder emails, and keeps a vendor list.
- But UIUC staff do not certify them in-house. Its page says labs must use accredited outside certifiers, paid by purchase order. In-house testing applies to fume hoods only, so insourcing cabinets is a risk, not current fact.
- Campus research safety also confirms "most BSCs on campus are Class II Type A2". The only documented nearby B2 cabinet is one at the USDA lab in Peoria, so the 5 B2 test reports NSF requires would have to be logged elsewhere.

**Model corrections: all accepted.**
- Base revenue wrongly included cabinet certification from month 4.
- Price growth counted the same mix shift twice.
- Capex at 12% of revenue forever overstated equipment spend.
- The model hiring a whole technician at 121 accounts was an artifact.
- The coordinator's harmonisation is right. **Revised base year-3 owner earnings are about $10k** (range −$5k to +$25k) as a student, or about $30–35k only if he goes full-time from year 2.

**New evidence on the balance requirement.**
- I still can't read the ISO 8655-6:2022 balance table. iso.org returns 403, and the free preview from the Estonian standards body sits behind a captcha form, which I didn't submit.
- My recollection of the 2002 edition agrees with the red team: pipettes of 10 µL and below need a 0.001 mg balance. I treat this as likely but unverified.
- Recent federal purchases put 6-digit microbalances at $15–35k. So the $6k starter kit only covers pipettes above 10 µL.

**Validation test: redesigned as the red team proposed.**
- The gating test is now supply-side: a written subcontract or apprenticeship from a named NSF-accredited incumbent that permits central-Illinois work.
- Purchase orders replace cabinet LOIs: at least 5 departments ordering a partner-performed route day of 25 or more cabinets.
- The pipette kill threshold rises from under $20 to under $24, the accredited competitor's price.

**Revised verdict:** weakened further. This fails as a primary capital-generation vehicle, so PARK it unless the supply-side test passes.

I added 4 sources (F07-S051 to S054) to `sources.jsonl`. No outreach and no form submissions; no other files changed.

Files are in /home/user/sandbox/atlas-60m/research/deep_dives/F07/:
- response_to_red_team.json
- sources.jsonl
