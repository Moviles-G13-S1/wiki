# Juliana's Sprint 4 Business Question

**Question:** Is there a relationship between the number of errors a user experiences and the number of products they save?

This is a **Type T* (1+2)** Business Question because it combines technical application performance information with user behavior.

Type 1 evaluates technical aspects of the application through recorded application errors.

Type 2 evaluates how users interact with WhyNot through the number of products they save.

Combining these two dimensions helps investigate whether technical problems are associated with lower engagement in one of WhyNot's core functionalities: saving products.

## Business motivation

Saving products is central to WhyNot's value proposition.

If users who experience more application errors also tend to save fewer products, the development team can investigate whether technical problems are creating friction in the user experience.

A positive correlation may instead indicate that more active users encounter more opportunities both to save products and to experience errors.

The analysis provides information that can support decisions about technical improvements and user engagement.

## Counting contract

- **Population:** Registered users with a valid creation timestamp who existed by the end of the selected analysis period.
- **Application errors:** Valid documents from the `applicationErrorEvents` collection, using the same validation criteria as Jeronimo's Sprint 3 Weekly App Errors BQ.
- **Saved products:** Existing documents in the `products` collection created during the selected period.
- **User association:** Error events are associated with users through `userId`, while products are associated with users through `ownerId`.
- **Time period:** Both collections are evaluated using the same calendar window in the America/Bogota timezone.
- **Available periods:** 4, 8 and 12 weeks, with 8 weeks as the default.
- **Zero records:** Registered users with no recorded errors or no saved products are included.
- **Invalid records:** Malformed documents are excluded, and invalid-record counts are returned by the backend.
- **Duplicate records:** Duplicate document identifiers are not counted twice.
- **Deleted products:** Products that no longer exist in Firestore are not included.

## Statistical analysis

The backend calculates the Pearson correlation coefficient between the number of recorded errors and the number of saved products per user.

The coefficient ranges from -1 to 1.

| Correlation | Interpretation |
|---|---|
| Negative | Users with more recorded errors tend to have fewer saved products |
| Approximately zero | Little or no linear association |
| Positive | Users with more recorded errors tend to have more saved products |

A correlation is only calculated when at least two users are available and both variables have sufficient variation.

Otherwise, the metric returns an unavailable correlation instead of displaying a misleading numerical result.

## Dynamic business insight

The dashboard automatically generates an interpretation according to the calculated correlation.

| Absolute correlation | Strength |
|---|---|
| Below 0.1 | Little or no linear association |
| 0.1 to below 0.3 | Weak |
| 0.3 to below 0.7 | Moderate |
| 0.7 to 1.0 | Strong |

The direction of the interpretation depends on whether the coefficient is positive or negative.

These thresholds are descriptive rules used by the dashboard, not statistical significance tests.

## Implementation

| Layer | Change |
|---|---|
| Backend | `functions/analytics/errors_vs_saved_products.py` reads users, applicationErrorEvents and products and calculates the correlation |
| Analytics endpoint | Registered in the existing `get_admin_analytics` callable |
| Admin Web | `src/errors-vs-saved-products-view.js` renders the analytics view |
| Flutter | Reuses existing application error tracking and product records |
| Database | Reuses existing Firestore collections without introducing a new collection |

### Backend

[errors_vs_saved_products.py](https://github.com/Moviles-G13-S1/whynot-back/blob/main/functions/analytics/errors_vs_saved_products.py) performs the data validation, counting, user-level association and statistical analysis.

The backend returns:

- Pearson correlation.
- Number of registered users analyzed.
- Total captured errors.
- Total saved products.
- Average errors per user.
- Average products per user.
- Users with and without errors.
- Users with and without saved products.
- Error and product count pairs for the scatter plot.
- Invalid-record counts.
- Analysis period and calculation status.

All business calculations are performed in the backend rather than in the dashboard.

### Admin dashboard

[errors-vs-saved-products-view.js](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/blob/main/src/errors-vs-saved-products-view.js) presents the results through:

- Four KPI cards.
- A scatter plot.
- Error distribution.
- Product distribution.
- Dynamic business insight.
- A selectable analysis period.

The horizontal axis represents application errors per user.

The vertical axis represents saved products per user.

Overlapping observations are grouped visually, with larger points representing more users with the same error and product counts.

## Ethical considerations

This analysis connects technical error records with user behavior through the user's UID.

Although this association is required to calculate the metric, the analytics response does not expose user identifiers.

The dashboard displays aggregate metrics and unidentified error-product count pairs instead of names, email addresses, or user profiles.

Access is restricted through the existing admin-only analytics endpoint.

Removing identifiers reduces privacy risks, but small or unusual groups could still create re-identification risks.

In a production application, users should be informed about the information collected, its purpose, retention and access restrictions.

## Evidence

- [Backend PR #33](https://github.com/Moviles-G13-S1/whynot-back/pull/33).
- [Admin Web PR #11](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/pull/11).
- Both pull requests are merged into main.
- [Backend tests](https://github.com/Moviles-G13-S1/whynot-back/blob/main/tests/test_errors_vs_saved_products.py).
- [Dashboard tests](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/blob/main/test/errors-vs-saved-products-view.test.js).

The analytics view was also evaluated using the Firebase emulator environment.

### Admin dashboard: correlation overview

The dashboard presents the Pearson correlation coefficient, the number of users analyzed, captured errors, saved products and the scatter plot.

![Correlation overview](evidence/juliana_bq_dashboard/01_dashboard_overview.png)

### Admin dashboard: business insight

The dashboard presents the distribution of errors and saved products, together with an interpretation that changes according to the calculated correlation.

![Business insight](evidence/juliana_bq_dashboard/02_business_insight.png)

## Interpretation and limits

- Correlation does not imply causation.
- More active users may have more opportunities to experience errors and save products.
- The analysis includes only captured technical errors.
- Deleted products are not included.
- Registered users who are inactive during the selected period may influence the correlation.
- The analysis does not normalize error counts by the number of sessions or user interactions.
- Pearson correlation measures linear association and may be influenced by outliers.
- A negative correlation should motivate further investigation rather than establish that errors directly cause lower engagement.