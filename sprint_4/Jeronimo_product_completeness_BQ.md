# Jerónimo: saved product completeness (Sprint 4 BQ, Type 2)

**Question:** What percentage of saved products are missing an image or a
product link?

This Type 2 BQ identifies missing product information that can affect how users
recognize a saved item or return to its store. It measures field presence; it
does not request URLs, verify that a link works, or try to load an image.

## Data and calculation

Read current `products` documents, projecting only `imageUrl` and `productUrl`.
All current saved products count, including those marked purchased; deleted
products do not. This is a current snapshot, without a date filter or retained
historical state.

A field is missing if it is absent, null, not text, empty, or contains only
whitespace. Any nonempty text counts as present, regardless of URL validity.

```text
incomplete = missingImage + missingProductUrl - missingBoth
incompletePercentage = incomplete / totalProducts × 100
```

Each product missing both fields counts only once in the headline. The separate
image and link percentages use the same total-products denominator. With no
products, counts are zero and percentages are null, rather than implying that
all data is complete.

The result includes `totalProducts`, each missing-field count and percentage,
`missingBothCount`, `incompleteCount` and `incompletePercentage`. For example,
four hypothetical products (one complete, one without image, one without link,
one without either) produce 50% missing image, 50% missing link and 75%
incomplete. This example is illustrative, not a production measurement.

## Backend

The independent `product_completeness` module implements a pure calculation
and a Firestore adapter. It is registered in the existing
`get_admin_analytics` callable, reusing its `admin: true` authorization check.
It adds no writes, collections, indexes, rules or mobile telemetry.

Request:

```json
{"metric": "product_completeness", "params": {}}
```

Source: [backend commit d184ddc](https://github.com/Moviles-G13-S1/whynot-back/commit/d184ddc),
[metric](https://github.com/Moviles-G13-S1/whynot-back/blob/d184ddc/functions/analytics/product_completeness.py),
[tests](https://github.com/Moviles-G13-S1/whynot-back/blob/d184ddc/tests/test_product_completeness.py).
Existing BQ calculation modules were not modified.

## Admin Web

**Sprint 4 → Product completeness** (`#/product_completeness`) displays the
headline percentage, total current products, individual missing-image/link
percentages and counts, and the overlap count. An explanation documents the
denominator and why the individual counts can overlap. The browser formats
backend results; it does not recompute the metric.

The shared session cache and Refresh behavior remain in use. Empty datasets
show unavailable percentages. The view uses the existing authentication,
loading, error and retry handling.

Source: [dashboard commit c7e96d3](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/commit/c7e96d3),
[view](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/blob/c7e96d3/src/product-completeness-view.js).

## Verification

The complete backend suite (**205 tests**), dashboard suite (**67 tests**) and
dashboard build passed when this BQ was implemented. Cases cover missing and
malformed fields, whitespace, empty datasets, overlap, projection, registration,
admin access, rendering, routing and the shared callable/cache contract.

After resolving the deployment credential configuration, the author confirmed
that the deployed metric worked in the dashboard. No production percentage or
dashboard screenshot is claimed in this document; the example above is synthetic.
