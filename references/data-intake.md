# Data intake
<!-- source: rewritten from takechanman1228/claude-ecom (ecom SKILL.md, data-sources.md) and widened to B2B CRM exports -->

## 1. Identify the file type
- **Transactions or orders:** one row per order or line, with date, amount, customer, and product.
- **Opportunities (B2B CRM):** one row per deal, with created date, close date, stage, amount, owner, account, won/lost, and close reason.
- **Leads:** one row per lead, with created date, source, attributes, and a converted flag.
- **Aggregates:** monthly totals and the like. These limit what can be analysed, so say so.

## 2. Map the columns
Run `python3 scripts/sa.py validate FILE` and show the mapping it proposes. Ask once about:
- Ambiguous dates (03/04: March or April?).
- Mixed currencies. Analyse one currency at a time; don't convert without a stated rate and date.
- The revenue definition: booked, billed, or net of refunds and credits.

## 3. Coverage report (always included)
Report these:
- First date, last date, and days covered.
- Rows in and rows excluded, by reason: test records, nulls, negatives, duplicates, other currencies.
- Share of revenue with a customer or account ID. Below 50%, customer analysis is unreliable.
- Whether the last period is partial.

## 4. Traps
- In a short history, early customers look "new" and recent customers haven't had time to repeat. State how long the observation window is.
- Refunds and cancellations need their own rows or a flag. If there are neither, say that revenue is gross.
- An opportunity's close date changes as the deal slips. Snapshot data (pipeline as it was on day X) beats current-state data for anything to do with forecasting.
