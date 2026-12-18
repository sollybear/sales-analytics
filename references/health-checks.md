# Health checks
<!-- source: check set adapted from takechanman1228/claude-ecom health-checks.md (rewritten); B2B checks are new -->

Run every check the data supports. For each, give the value, the trend against the prior equal period, and a status: **pass / watch / act**. Set thresholds from the user's own history: watch if the value is worse than the trailing median, act if it's worse than the worst prior period. Mark any outside threshold as unsourced. A check that can't run says why.

## Revenue and orders
| Check | Measure |
|---|---|
| Trend | Month-on-month change in daily revenue, orders and AOV over complete months |
| Volatility | Coefficient of variation of daily revenue |
| Large-order dependency | The largest order's share of revenue |
| Customer concentration | Top 10% of customers' share of revenue |
| Product concentration | Top 20% of products' share of revenue |

## Customers
| Check | Measure |
|---|---|
| Repeat rate | Share of customers with at least 2 purchases, over equal observation windows |
| Time to second purchase | Median days |
| Repeat revenue share | Revenue from orders after each customer's first |
| Lapsed value | Revenue of customers past 2× their usual purchase gap |

## Pricing and discount
| Check | Measure |
|---|---|
| Discount rate | Total discount ÷ list revenue, and its trend |
| Discounted-deal share | Share of orders or deals with any discount |
| Discount depth vs win rate | Does a deeper discount actually win more? Bucket deals by discount and compare win rates |

## B2B pipeline (when opportunity data exists)
| Check | Measure |
|---|---|
| Coverage | Open pipeline ÷ remaining target, against the required coverage = 1 ÷ historical win rate |
| Win rate | By value and count, by segment, and its trend |
| Cycle length | Median days from create to close, won vs lost |
| Stage ageing | Share of open deals older than 2× the median for their stage |
| Slippage | Value of deals whose close date moved out of the period |
| Hygiene | Past close dates, missing amounts, no next step: given as "N of M" |
| Loss reasons | Top reasons by value. Flag the "other" bucket if it's above 20% |
