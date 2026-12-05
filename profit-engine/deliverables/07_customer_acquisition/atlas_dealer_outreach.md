# Atlas dealer outreach package (DRAFTS: nothing has been sent)

**Goal:** In 90 days, recruit independent Midwest used-construction and vocational equipment dealers who send Atlas financing deals.

**Success (test A in `08_atlas_package.md`):**
- 40 dealers contacted
- 8 or more meetings
- 4 or more dealers sending deals
- 2 or more funded deals

**Authorization gate:** every email, call and visit below needs the owner's go-ahead. Send them from the owner's own mailbox, under the owner's name.

## 1. Build the target list (about 3 hours, manual, within site rules)

Who qualifies:
- Independent dealers of used compact/mid construction equipment, trucks, trailers or vocational bodies.
- Located in IL, WI, IN, IA, MO or KY.
- 10–200 units in stock.
- No captive-finance banner on their site, or only "OAC through [OEM] Financial" for new units.

| Source | How | Rules (observed) |
|---|---|---|
| Kioti dealer list | Read the plain HTML page slowly, by hand | No robots block |
| Dealers' own websites | Look for "financing" pages. A dealer showing only a generic application form is a target. | Read only |
| State equipment-dealer associations, AED member directory | Browse by hand | AED/EDA directories not confirmed |
| Clicklease partner sitemap (2,123 dealers) | Shows who already uses a sub-$30k point-of-sale lender. Pitch them $30k–$300k, which Clicklease does not cover. | Public sitemap |
| Signal Engine | Contractors with new 3+ truck fleets or $250k+ permits. Ask them, when relevant, which dealer they buy from. | Internal |

Do **not**:
- scrape Kubota's locator (its robots file blocks the API);
- scrape MachineryTrader dealer pages (blocked);
- scrape IronPlanet search (blocked);
- scrape Google Maps (its terms prohibit it).

Record each dealer in the Workbench pipeline or a sheet: name, city, owner or GM, email, phone, inventory focus, current finance partner if shown, date contacted, outcome.

## 2. Email sequence

**Personalise the first line every time.** The bracketed text must be specific to that dealer.

**Email 1: day 0.** Subject: `Financing for the [used 2019 CAT 259D / tandem dump] on your lot`

> Hi [First name],
>
> I'm [Owner], an equipment-finance broker based in [city]. I work with 30+ lenders. Several of them like used construction and vocational equipment that the OEM finance arms won't touch: older units, private-party trades, and newer businesses.
>
> When a customer asks "what would the payment be?", I can text you a monthly figure within about 15 minutes. I can also send the customer a soft-pull pre-qualification link. It doesn't touch their credit, and most deals up to $250k are decided on the application alone.
>
> Would a 15-minute visit next week be useful? I'd bring a payment sheet for three units on your lot so you can see how it works.
>
> [Owner name] · [Company] · [phone] · [physical mailing address]
> Not interested? Reply "no thanks" and I won't email again.

**Email 2: day 4, only if no reply.** Subject: `Re: financing for your used inventory`

> [First name], one example. On a $68,000 used excavator, a 2-year-old business with 680 credit typically sees about [run the Workbench calculator: e.g. $1,4xx/month over 60 months with $0 down]. Your customer gets that number before they leave your lot. Happy to show you how in 15 minutes, or just reply with a unit and I'll send the payment.

**Email 3: day 10, last.** Subject: `Closing the loop`

> I'll leave it here. If a customer ever gets turned down by the bank or the OEM finance arm, forward me the unit and their business name and I'll tell you within a day whether I can place it. [Owner] · [phone]

**Rules for these emails:**
- Never claim a lender relationship, an approval rate or a speed you have not actually set up and seen. Example: only say "30+ lenders" once Atlas is approved with them; until then, say "I work with lenders that…".
- Fill in payment examples from the Workbench, and label them as estimates subject to credit approval.
- Include the physical address and the opt-out every time (CAN-SPAM).

## 3. Visit script: 15 minutes

1. **(2 min) Their process.** "When a customer needs financing, what happens today? Who do you send to? What gets declined?"
2. **(5 min) Show a payment sheet** for three of their units. Use the Workbench calculator, print to PDF.
3. **(3 min) The offer:**
   - same-day payment quotes;
   - a soft-pull pre-qualification link they can text to customers;
   - Atlas handles all lender paperwork;
   - the dealer is paid in full by the lender at funding;
   - no cost to the dealer.
4. **(3 min) Their objection.** Use the Workbench "objections" tab.
5. **(2 min) Ask for one specific deal.** "Is there a customer this month who stalled on financing?"

## 4. One-pager text (print or PDF)

**[Company]: financing for used construction and vocational equipment, $25,000–$300,000**
- Payment quote to your customer the same day; application-only decisions up to about $250k on many programs
- Older units, private-party, start-ups and B–D credit placed with specialist lenders
- You are paid by the lender at funding. No cost to the dealer and no recourse to you.
- Contact: [owner] · [phone] · [email]

*All financing is subject to lender approval.*

## 5. Track and decide

Log every contact. At 40 contacts, compute meetings ÷ contacts and active dealers ÷ meetings, and put the measured "deals per active dealer" into the dashboard's Atlas tab.

| Result after 40 contacts | Action |
|---|---|
| Fewer than 3 meetings | Change the offer (e.g. guaranteed same-day quote) or the vertical (medical/dental, trailers) |
| 3–7 meetings | Keep going; refine the pitch from the objections you hear |
| 8 or more meetings | Expand to 100 dealers and start the Y2 rep search early |
