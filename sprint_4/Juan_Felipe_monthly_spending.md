# Monthly Spending Summary – Kotlin (Sprint 4 feature)

Monthly Spending Summary for the Android app (Flutter counterpart: Jerónimo). From Purchases, it shows how much was spent each month and in which categories. Each category opens **Category Spending Detail**, the new view of this sprint, with the purchases behind it.

It supports the value proposition: after saving and buying products, the user can see where the money went and plan the next purchases.

| Strategy | Where it is used |
|---|---|
| Concurrency | Products and category names are read in parallel on `Dispatchers.IO`; the summary is computed on `Dispatchers.Default` with nested `async` per month and per category; the result is saved on IO and shown on Main. |
| Local storage | SQLite (`SQLiteOpenHelper`, `whynot_spending.db`) with each user's purchases and the time of the last sync. |
| Caching | In-memory `SparseArrayCompat` keyed by month (`yyyyMM`) with the computed months and their purchases. |
| Eventual connectivity | Offline, the last summary saved on the phone is shown as possibly outdated, with Retry; it refreshes by itself when the connection returns. |

## What the user sees

- A **Monthly spending ›** button on Purchases.
- A month selector (‹ ›) over the months that have purchases, the month total and the number of purchases.
- One row per category: total, share of the month and a bar relative to the biggest category. Purchases marked offline show **pending sync**.
- **Category Spending Detail**: category total, share of the month and each purchase with name, brand, date and price.
- Offline: a banner and "Last updated <date>. It may be outdated." with **Retry**.

### Visual evidence

| Monthly spending | Category Spending Detail | Offline | Back online |
|---|---|---|---|
| ![Monthly spending](evidence/juan_felipe_spending/01_summary.png) | ![Category detail](evidence/juan_felipe_spending/02_category_detail.png) | ![Offline](evidence/juan_felipe_spending/03_offline.png) | ![Back online](evidence/juan_felipe_spending/04_back_online.png) |

## Architecture (MVC)

View [`SpendingScreens`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/screens/spending/SpendingScreens.kt) and [`SpendingRoutes`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/screens/spending/SpendingRoutes.kt) (they only draw and forward events) → Controller [`SpendingController`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/controller/SpendingController.kt) → Model [`Spending`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/Spending.kt), [`SpendingCache`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/SpendingCache.kt) and the repository [`SqliteSpendingStore`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/SqliteSpendingStore.kt). The purchases come from the existing `ProductRepository`; nothing new is written to Firestore.

## Concurrency

`SpendingController.refresh` opens a `coroutineScope` with two `async` jobs on `Dispatchers.IO`: the user's products and the category names. Both run at the same time and the summary waits for both.

Grouping and totals are CPU work, so `summarize` runs on `Dispatchers.Default` with one `async` per month and, inside each month, one `async` per category, joined with `awaitAll`.

The new summary is written to SQLite on IO and Compose updates the screen on Main. Leaving the screen cancels the work, and `CancellationException` is always rethrown.

## Local storage

SQLite through `SQLiteOpenHelper` (`whynot_spending.db`) with two tables:

| Table | Content |
|---|---|
| `spending_purchase` | One row per purchased product and user: month, category, name, brand, price, date and whether it is still pending. |
| `spending_sync` | Time of the last successful sync per user. |

Each refresh replaces the user's rows in a single transaction, so a half-written summary is never read. The data is relational and is grouped by month and category, which fits SQL queries better than key-value storage. Room was not used because its code generator (KSP) conflicts with the project's Android Gradle plugin version. The data is deleted on sign-out.

## Caching

`SpendingCache` stores the computed months in a `SparseArrayCompat<MonthSpending>` and their purchases in a `SparseArrayCompat<List<SpendingPurchase>>`, keyed by the month as an `Int` (`202611`). Int keys avoid boxing and the per-entry objects of a `HashMap`.

Changing months or opening a category reads from memory, with no SQLite or network work. The cache holds one user at a time and is invalidated when a purchase is marked or changed (`onPurchasesChanged`) and on sign-out.

## Eventual connectivity

| Situation | Behavior |
|---|---|
| Online | The summary is computed from the products and saved to SQLite. |
| Offline, data on the phone | The SQLite summary is shown with "Last updated…, it may be outdated" and Retry. |
| Offline, nothing saved | A specific message and Retry. |
| Purchase marked offline | It is counted and labeled **pending sync** until the server confirms it. |
| Connection returns | The screen refreshes by itself and replaces the local copy. |

## Sprint 3 correction: local storage for Smart Recommendations

In Sprint 3 the recommendation feature had caching but no local storage. [`LocalFileRecommendationStore`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/LocalFileRecommendationStore.kt) keeps the last recommendation of each user as a JSON file (`files/recommendations/<uid>.json`). It is written on `Dispatchers.IO` to a temporary file that then replaces the old one, so an interrupted write never leaves a broken file.

`RecommendationController` uses it as the offline fallback after the in-memory cache, even after closing the app. It is deleted when a recommendation is saved, when the profile changes and on sign-out.

## Micro-optimization

See [Micro-optimization of Monthly Spending](profiling/juan_felipe/README.md).

## Verification

- [`SpendingControllerTest`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/test/java/com/example/whynotkotlin/controller/SpendingControllerTest.kt) (10 tests) and [`RecommendationFileStoreTest`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/test/java/com/example/whynotkotlin/controller/RecommendationFileStoreTest.kt); the whole Kotlin suite passes.
- Tested on a Samsung Galaxy A35: online, airplane mode, after force-closing the app, and on reconnection.
