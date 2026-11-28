# Martín: Saved products unpurchased for more than 30 days (Sprint 4 BQ, Type 2)

**Question:** How many saved products have stayed unpurchased for more than 30 days?

| Owner | Type | Rationale |
|---|---|---|
| Martín Riveira | **Type 2** | WhyNot helps users keep track of products they want to buy. This metric shows how many saved items are still pending more than 30 days after they were added. |

## Data: `products`

The backend uses two fields already stored in each Firestore product document. Both Android and Flutter contribute through the products their users save.

| Field | How it is used |
|---|---|
| `purchased` | A product is eligible when its current value is `false`. Marking it as purchased removes it from the next count. |
| `createdAt` | The backend compares the product’s creation timestamp with the UTC cutoff. A missing or invalid timestamp is excluded. |

Each document represents one saved item. If two users save the same product, both documents count when they meet the conditions.

## Calculation (backend)

[`unpurchased_over_30_days.py`][metric] implements the calculation. The shared admin callable [`get_admin_analytics`][endpoint] registers it under the metric name `unpurchased_over_30_days`.

1. Record the current UTC time and subtract 30 days to get the cutoff.
2. Query `products` for documents where `purchased` is `false`, requesting only `createdAt` and `purchased`.
3. Count each document whose valid `createdAt` timestamp is **strictly earlier** than the cutoff.
4. Return `count` and `cutoffUtc`, the exact timestamp used for the comparison.

| Saved item at the time of the request | Counts toward the total? |
|---|---|
| Saved 31 days ago and still unpurchased | Yes |
| Saved exactly 30 days ago and still unpurchased | No |
| Saved 29 days ago and still unpurchased | No |
| Saved 40 days ago and already purchased | No |

The count can change even when nobody edits a product. For example, an item saved exactly 30 days ago becomes eligible as soon as it passes the cutoff, provided it is still unpurchased.

## Admin Web

The dashboard can request the metric through the existing admin-only `get_admin_analytics` callable with the payload `{"metric":"unpurchased_over_30_days"}`. In the callable response, `data.count` is the number to display and `data.cutoffUtc` identifies the cutoff used. A count of `0` is a valid result.


## Verification

All three [backend unit tests][tests] passed.

| Test | What it verifies |
|---|---|
| `test_strict_age_and_current_purchase_state` | A pending product one microsecond older than the cutoff counts. A product exactly at the cutoff is excluded. The test also covers equivalent timestamps in different time zones, purchased items, and invalid dates or purchase flags. |
| `test_counts_documents_individually` | Two qualifying documents count as two saved items. An empty collection produces zero. |
| `test_firestore_adapter` | The backend queries the `products` collection with `purchased == false`. An empty query result returns a count of zero and a cutoff with time-zone information. |

## Interpretation

The result describes the saved items that are still pending when the administrator requests the metric. It can help the team decide whether to investigate long-pending saves. It cannot establish why a user waited or whether they bought the item without recording the purchase in WhyNot.

[metric]: https://github.com/Moviles-G13-S1/whynot-back/blob/main/functions/analytics/unpurchased_over_30_days.py
[endpoint]: https://github.com/Moviles-G13-S1/whynot-back/blob/main/functions/analytics/endpoint.py
[tests]: https://github.com/Moviles-G13-S1/whynot-back/blob/main/tests/test_unpurchased_over_30_days.py
