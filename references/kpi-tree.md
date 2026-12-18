# KPI trees and driver decomposition
<!-- source: KPI decomposition idea from takechanman1228/claude-ecom (rewritten); B2B tree and additive split are new -->

## 1. Pick the tree

**Orders / transactional**
```
Revenue = Customers × Orders per customer × Average order value
Customers = New + Returning
```

**B2B pipeline**
```
Bookings = Opportunities closed × Win rate × Average won deal size
Opportunities closed = Pipeline created (lagged by cycle length) × Share reaching a decision
Bookings = New logo + Expansion + Renewal
```

## 2. Decompose the change between two periods
For a product of factors `Y = A × B × C`, split ΔY into contributions using the log split (exact, and order-independent):

```
share_i = ln(X_i,now / X_i,before) / ln(Y_now / Y_before)
contribution_i = ΔY × share_i
```

If any factor is 0, or doesn't change sign, fall back to sequential substitution and state the order used. `sa.py decompose` does both.

For mix (new vs returning, or segments), report each segment's own change plus the share-shift effect.

## 3. Report
| Driver | Before | Now | Change | Contribution to ΔRevenue |
|---|---|---|---|---|

Then: "X explained £a of the £b change." Every cause beyond the arithmetic is labelled a **hypothesis**, with the data that would confirm it.

## 4. Breakdowns
Break the largest-contributing driver down by segment, owner, product or region, and sort by contribution. Stop when one row explains more than half the change, or after 2 levels.
