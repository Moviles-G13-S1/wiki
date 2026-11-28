# Nearby store detail opens per week (Sprint 4 BQ, Type 3)

**Question:** How many users open a nearby store's detail per week?

| Owner | Type | Rationale |
|---|---|---|
| Juan Felipe Sáenz | **Type 3** (new or updated features) | Nearby stores are a context-aware feature added in earlier sprints. The number of different users opening a store's detail each week shows whether the feature is actually used, and whether it is worth improving (more stores, better ranking) or rethinking. |

## Data: `uxEvents`

Tapping **View store details** on the Home nearby-store card writes one `uxEvents` document:

| Field | Value |
|---|---|
| `eventName` | `nearby_store_detail_opened` |
| `source` | `home_nearby_store` |
| `platform` | `android` or `ios` |
| `userId` | The signed-in user |
| `createdAt` | Server time |

- The event is written only when a store is actually shown.
- [`firestore.rules`](https://github.com/Moviles-G13-S1/whynot-back/blob/main/firestore.rules) accepts it only for the signed-in user and these values.
- **Eventual connectivity:** offline, Firestore queues the write and sends it when the connection returns.

## Calculation (backend)

[`nearby_detail_opens.py`](https://github.com/Moviles-G13-S1/whynot-back/blob/main/functions/analytics/nearby_detail_opens.py), registered as `nearby_detail_opens` in `get_admin_analytics`:

- Distinct users per Monday-to-Sunday week, Bogotá time, over a window of 4, 8 or 12 weeks. Several opens by one user in a week count once.
- Also returns the current (partial) week, the previous full week, the weekly average, total opens and distinct users per platform.
- Unit tests in `tests/test_nearby_detail_opens.py`.

## Admin Web

The **Nearby detail opens** view (Sprint 4 group) shows the current and previous week, the weekly average, one bar per week and the split by platform, with a 4 / 8 / 12-week selector ([`nearby-detail-opens-view.js`](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/blob/main/src/nearby-detail-opens-view.js)).

![Nearby detail opens in the Admin Web](evidence/juan_felipe_nearby_bq/01_admin_web_nearby_detail_opens.png)

With the backend deployed (2026-11-27), the current week shows 1 user and 2 opens from the Android app.

## Limits

- Only opens from Home are counted, not other entry points.
- iOS rows stay empty until the Flutter app records the same event.
- Weeks before the event existed show zero.
