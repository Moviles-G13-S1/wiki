# Micro-optimization of Monthly Spending (Android)

**Platform:** Kotlin – Android · **Feature:** Monthly Spending Summary · **Device:** Samsung Galaxy A35 (Android 16) · **Date:** November 27, 2026

## 1. Scenario and tool

Android Studio Profiler → **Track Memory Consumption (Java/Kotlin Allocations)**, debug build. Same scenario before and after:

1. Purchases → **Monthly spending**.
2. Open each of the 3 categories and go back.
3. Back to Purchases and open Monthly spending again, twice.

## 2. Problem found

Every recomposition of the summary repeated work that does not change while the month is the same:

- each category row recomputed the maximum of all categories (O(n) per row, O(n²) per screen);
- each row formatted its percentage with `String.format`, which creates a `Formatter` and several strings;
- each purchase row created a new `SimpleDateFormat`;
- a new navigation object for the bottom bar was created on every recomposition.

## 3. The optimization

- Rows are precomputed once per loaded month with `remember(month)` into immutable models (`CategoryRowUi`, `PurchaseRowUi`) that already hold the labels, the percentage and the bar size.
- One date formatter per list instead of one per row.
- Rows are wrapped in `key(id)` and receive one remembered click lambda, so Compose can skip rows that did not change.
- The month selector uses `derivedStateOf` and `remember` for the previous/next month and its label.
- The bottom-bar navigation object is created once per screen with `remember`.

Code: [`SpendingScreens.kt`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/screens/spending/SpendingScreens.kt), [`SpendingRoutes.kt`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/screens/spending/SpendingRoutes.kt).

**Before**

```kotlin
load.month.categories.forEach { category ->
    CategoryRow(
        category = category,
        monthTotal = load.month.total,
        maxTotal = load.month.categories.maxOf { it.total },   // O(n) for every row
        onClick = { onCategoryClick(load.month.yearMonth, category.categoryId) } // new lambda each time
    )
}

// inside CategoryRow, on every recomposition
Text("${category.purchaseCount} purchases · ${String.format(Locale.US, "%.0f", share)}%")

// inside PurchaseRow, on every recomposition
val date = SimpleDateFormat("d MMM yyyy", Locale.US).format(Date(purchase.purchasedAtMillis))
```

**After**

```kotlin
val rows = remember(month) { categoryRows(month.categories, month.total) } // once per month
val onRowClick: (String) -> Unit = remember(month.yearMonth, onCategoryClick) {
    { categoryId -> onCategoryClick(month.yearMonth, categoryId) }
}

rows.forEach { row ->
    key(row.categoryId) { CategoryRow(row = row, onClick = onRowClick) }
}

@Immutable
private data class CategoryRowUi(
    val categoryId: String,
    val name: String,
    val totalLabel: String,
    val barFraction: Float,
    val detail: String
)
```

## 4. Results

| | Before | After |
|---|---|---|
| Allocations (app heap) | 455,115 | 90,472 |
| Shallow size | 17.08 MB | 3.55 MB |
| `Formatter` objects | created on every row recomposition | 0 |
| `SimpleDateFormat` objects | one per purchase row | 0 |

| Before | After |
|---|---|
| ![Before, all classes](before_all.png) | ![After, all classes](after_all.png) |
| ![Before, spending classes](before_spending.png) | ![After, Formatter](after_formatter.png) |
| | ![After, SimpleDateFormat](after_simpledate.png) |

## Limits

The "before" recording ran with the Layout Inspector attached and lasted longer (about 1:10 vs 1:00), so part of the total difference comes from the measurement conditions. The class-level comparison (`Formatter` and `SimpleDateFormat` dropping to zero) isolates the effect of the change.
