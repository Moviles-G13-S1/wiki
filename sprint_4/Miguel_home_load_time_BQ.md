# Miguel: Home load time per platform (Sprint 4 BQ, Type 1)

**Question:** What is the average loading time of the Home screen per platform?

| Owner | Type | Rationale |
|---|---|---|
| Miguel Velandia | **Type 1** (app telemetry) | It measures how the app performs, not what users do. Home is the first screen after sign-in, so a slow Home is the first impression of the app; the number tells the team which platform needs work and proves whether an optimization helped. It is the metric the Sprint 4 Home [micro-optimization](profiling/miguel/README.md) is judged by. |

Before Sprint 4 the team had a single Type 1 BQ; the Sprint 1 minimums require one, and this BQ adds the second.

## Data: `screenLoadEvents`

Each app writes one event every time Home finishes loading while online:

| Field | Value |
|---|---|
| `userId` | The signed-in user |
| `screen` | `home` |
| `durationMs` | From opening Home until its nearby store and recommendation have loaded (both load in parallel) |
| `platform` | `android` (iOS can record the same event) |
| `createdAt` | Server time |

- **Android**: [`ScreenLoadController`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/controller/ScreenLoadController.kt) starts a measurement when Home's `loadHome` begins and finishes it when both sections are done. It uses `SystemClock.elapsedRealtime()` (monotonic: changing the phone's clock cannot corrupt a duration). A load abandoned by leaving Home is not recorded. The same interval is an async System Trace section, `WhyNot#homeLoad`, so the profiler shows exactly what the BQ measures. [`FirebaseScreenLoadRepository`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/ScreenLoadRepository.kt) writes the event.
- **Eventual connectivity**: only loads that started online are recorded, because offline Home skips the network and would distort the average. The write is fire-and-forget; if the connection drops before it is sent, Firestore keeps it queued and sends it later.
- **Rules** (`firestore.rules`): create only, own `userId`, `screen == "home"`, `durationMs` an integer between 1 and 120 000, `platform` `android` or `ios`, `createdAt == request.time`; only admins read; nobody updates or deletes. 3 emulator rules tests.

## Calculation (backend)

[`home_load_time.py`](https://github.com/Moviles-G13-S1/whynot-back/blob/main/functions/analytics/home_load_time.py), registered as `home_load_time` in `get_admin_analytics`:

- Reads `screenLoadEvents` with a single equality filter (`screen == "home"`), so no composite index is needed.
- Per platform and overall: number of loads, **average** (the answer), median, 90th percentile, fastest and slowest. The median and p90 are shown because one cold Cloud Function or slow GPS fix pulls the average up.
- `fastestPlatform` once both platforms have loads; invalid events are counted and left out; optional `days` window (7 or 30).
- 8 unit tests in `tests/test_home_load_time.py`; the full backend suite passes.

## Admin Web

The **Home load time** view (Sprint 4 group) shows the overall average and p90, a bar per platform and a table with loads, average, median, p90, fastest and slowest per platform ([`home-load-time-view.js`](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard/blob/main/src/home-load-time-view.js), 4 tests).

With the backend deployed (2026-11-27), five Home loads on the Samsung Galaxy A21s give an Android average of **1.72 s** (median 2.08 s, p90 3.17 s); iOS stays empty until the Flutter app records the event.

![Home load time in the Admin Web](evidence/miguel_home_load_time/admin_web_home_load_time.jpg)

## Measured values (Samsung Galaxy A21s, cold starts)

| | Average Home load |
|---|---|
| Before the micro-optimization | 8 744 ms |
| After the micro-optimization | 2 759 ms |

## Limits

- The duration includes network time (Cloud Functions and Firestore), so it varies with the connection and with cold function starts.
- Loads before the event existed are not counted. The iOS app must record the same event for the per-platform comparison; until then the iOS row is empty.
