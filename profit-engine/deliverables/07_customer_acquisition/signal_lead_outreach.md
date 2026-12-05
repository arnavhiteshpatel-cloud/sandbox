# Signal Engine lead outreach (Atlas side test B): DRAFTS, nothing sent

**Scope:**
- 300 hand-worked equipment-finance leads over 90 days.
- **Kill rule:** fewer than 2 funded deals means direct outreach stops (red team RT3).
- **Authorization gate:** the owner approves each batch before anything is sent.

## Which leads

`signalengine leads --need equipment_finance --tier B` first, then C.

| Signal | Why it matters | What to verify before contacting |
|---|---|---|
| New private fleet with 3+ trucks at an established business | They are buying or titling trucks now; trailers, bodies and support equipment often follow | Search the state registry for time in business; check the `same_address_carrier` flag (possible re-registration); open the SAFER link |
| Contractor on a $250k+ permit | Equipment and rental needs for the job | Confirm the company is the contractor of record; check its website |
| Heavy-industry federal award under $2M | Mobilisation equipment for the contract | Open the USAspending link; check place of performance and that the firm is 2+ years old |

Skip:
- pending or new trucking authorities and single-truck carriers (start-up paper, saturated market);
- anything flagged `individual` (already excluded by default);
- businesses outside your licensed states.

## Templates

Send by email only. No texts. No calls to cell numbers without consent. Mention the public record, briefly and factually. Never imply surveillance, and never claim an approval.

**Fleet registrant.** Subject: `Equipment financing for [Company]'s fleet`

> Hi [Name],
>
> I saw that [Company] registered its own truck fleet with the U.S. DOT recently. Congratulations on the growth. I'm an equipment-finance broker in [state]. I place trucks, trailers, bodies and jobsite equipment with lenders that like established contractors, usually on the application alone up to about $250k.
>
> If you're adding units this quarter, I can send you two or three payment options within a day. Worth a reply?
>
> [Owner] · [Company] · [phone] · [physical address] · Reply "stop" and I won't email again.

**Permit contractor.** Subject: `Equipment for the [street] project`

> Hi [Name], I saw [Company] is the contractor on the [project/street] permit. If the job needs equipment you'd rather finance than rent, I can get payment options on new or used units from several lenders within a day, with no hard credit pull to start. [signature + opt-out]

**Federal award winner.** Subject: `Congratulations on the [agency] award`

> Hi [Name], congratulations on the recent [agency] award. If the contract needs equipment or vehicles, I arrange equipment financing for contractors (application-only up to about $250k on many programs) so you can keep your bank line free for payroll. A short call this week? [signature + opt-out]

## Log every outcome

```bash
signalengine mark <id> contacted --note "fleet email 12/9"
signalengine mark <id> replied
signalengine mark <id> qualified
signalengine mark <id> won  --note "funded $68k, 5 pts"
signalengine mark <id> do_not_contact
```

After 90 days, compare won/lost against score and signal type, then reweight `config/scoring.json`. Put the measured funnel rates into the dashboard's "Signal Engine outreach funnel" tab.
