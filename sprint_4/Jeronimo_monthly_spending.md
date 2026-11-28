# Jerónimo: Monthly Spending Summary and Category Spending Detail (Flutter)

Jerónimo implemented the Flutter counterpart of Juan Felipe's Android feature.
From **Purchases**, the **Monthly Spending** button opens the monthly summary;
selecting a category opens **Category Spending Detail** for that same month.

The feature helps users review their purchases and see which categories account
for their spending. It uses existing purchased products rather than adding
analytics events or changing the shared backend.

## What the user sees

- A month selector, total recorded spending and number of purchased products.
- Categories ordered by total, with each amount and share of the month's total.
- A category detail with its total and the included products, recorded prices,
  brands and purchase dates.
- Last synchronization time and connectivity/stale-data notices.
- Separate states for a confirmed zero-purchase month and unavailable local data.

## Calculation and architecture

Only the authenticated owner's products with `purchased == true` and a finite,
nonnegative `price` count. Each recorded product price is rounded to integer
cents before summation. Months come from `purchasedAt` in Colombia (UTC−05:00).
Products without a purchase date are counted in a separate note, not assigned
to their creation month. Purchased products deleted later leave this summary.

The amounts are the prices stored on the products, **not verified checkout
payments**. There is no currency field or currency conversion; the display
uses the existing Purchases `$` convention. Both screens share one controller
and the same snapshot so the category detail reconciles with the summary.

| Responsibility | Implementation |
|---|---|
| Entry and routes | `PurchasesScreen`, `AppRoutes.monthlySpending`, `AppRoutes.categorySpendingDetail` |
| Summary / category detail | `MonthlySpendingScreen`, `CategorySpendingDetailScreen` |
| Data, connection and month coordination | `MonthlySpendingController` |
| Immutable models and date rules | `monthly_spending.dart` |
| Computation / memory cache | `MonthlySpendingCache`, `calculateMonthlySpending` |
| Device persistence | `SqliteSpendingStore`, schema version 6 |

Source commit: [`a7e2ab5`](https://github.com/Moviles-G13-S1/whynot-front-flutter/commit/a7e2ab5861519dc6103bea5dabedd94d95c7afe8).
The [source contract and review steps](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/a7e2ab5861519dc6103bea5dabedd94d95c7afe8/docs/monthly-spending.md)
describe the full flow. The implementation changes only the Flutter repository.

## Local storage: SQLite

`SqliteSpendingStore` persists one account's server-confirmed purchases and last
sync time in `spending_purchases` and `spending_sync`, in the existing local
SQLite database. Schema version 6 adds these tables without replacing the
draft, recommendation-history, store-summary or search tables.

A transaction replaces that account's entire snapshot, including a confirmed
empty collection. This removes products deleted remotely on the next successful
sync and distinguishes "no local snapshot" from "known empty purchases".
Sign-out clears the account's copy; controller session checks guard displayed
data. The mobile implementation uses sqflite; the existing web adapter persists
the database through IndexedDB for browser review.

## Caching: LRU in memory

The cache keeps up to **six monthly calculations** for the current account and
snapshot. Looking up a month updates its recency. When full, it evicts the least
recently accessed month, rather than the least frequently used one.

Concurrent misses for the same month share the pending worker. New product
snapshots and disposal invalidate the cache; results from an old generation
cannot repopulate it. SQLite is durable storage, while this LRU avoids repeating
calculations during month navigation in the same screen session.

## Concurrency: background isolate

Flutter `compute` runs grouping, sorting and summation with debug label
`monthly_spending_worker`. On native Android/iOS it executes on a background
isolate. Only plain purchase records cross that boundary; SQLite, Firebase and
widget objects stay outside it. Obsolete month selections cannot replace the
current result.

On Flutter Web, `compute` runs on the main event loop; the browser validation
does not demonstrate a separate web worker or an iPhone isolate recording.

## Eventual connectivity

On entry, restore the SQLite copy before listening for Firestore data. Existing
totals and the category detail remain navigable offline, including after a
restart with a restored Firebase session and a previously saved snapshot.

The offline notice appears on Purchases and both new screens. Without a local
snapshot, the summary explains that a connection is needed instead of showing
an invented zero. Server/cache metadata and pending writes are kept distinct:
partial cache-only data never overwrites the confirmed device snapshot.

When transport returns, the controller retries its stream automatically; manual
Refresh/Retry is available online. A Wi-Fi signal alone does not certify server
access. Failed reads preserve the last snapshot, and a local storage failure
does not hide online results. The initial wait is bounded to twelve seconds.

## Validation

At implementation time, `flutter analyze`, the web build and **253 Flutter
tests** passed. New tests cover month boundaries, cents, grouping, native
worker execution, LRU eviction and stale workers, SQLite restart/atomicity/
migration, account isolation, no-cache presentation and the drill-down flow.
The functional review was confirmed in the development session. These checks
do not imply an iPhone physical-device or airplane-mode recording.

The later Home/Profile micro-optimization has separate
[profiling evidence](profiling/jeronimo/README.md) and does not change this
feature's calculation or persistence contract.
