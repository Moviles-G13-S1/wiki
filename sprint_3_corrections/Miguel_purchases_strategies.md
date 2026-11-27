# Miguel: concurrency, local storage and caching in Purchases (Sprint 3 feedback)

In the Sprint 3 viva Miguel's concurrency, local storage and caching work was not recognized. These changes apply that feedback to **Purchases**, Miguel's Sprint 3 feature (purchases and the money-saved BQ), with one explicit strategy of each kind. The Sprint 4 [Global Product Search](../sprint_4/Miguel_product_search.md) also has its own concurrency, local storage, caching and eventual connectivity.

Before, [`PurchasesScreen`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/screens/purchases/PurchasesScreen.kt) filtered and sorted the list inside the composable, on the main thread, on every recomposition, and forgot the chosen order when the screen closed. Now [`PurchasesController`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/controller/PurchasesController.kt) prepares the list and the screen only draws it.

| Strategy | What it does | Code |
|---|---|---|
| **Concurrency** | The list is a Flow that combines the products with the chosen order; filtering and sorting run on `Dispatchers.Default` through `flowOn`, and the result is shared with `stateIn`. The main thread only draws. | `PurchasesController.purchases` |
| **Local storage** | The chosen order (Low to high / High to low) is saved per user with **Jetpack DataStore Preferences** (`purchases_preferences`, key `<uid>.sort`) and restored when Purchases opens, also after closing the app. | [`DataStorePurchaseSortStore`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/PurchaseSortStore.kt) |
| **Caching** | Each order already computed is memoized in an **`ArrayMap`** (Android's memory-efficient map for a few keys). Switching back to an order reuses the list instead of filtering and sorting again; a new product list (a purchase marked, a product edited or deleted) empties it. | [`PurchasesSortCache`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/Purchases.kt) |

**Why these choices:** DataStore, because one small value per user is key-value data and DataStore writes it asynchronously and transactionally, off the main thread. `ArrayMap`, because there are only three possible orders: a hash map would waste memory, and an LRU would never evict anything. `Dispatchers.Default`, because filtering and sorting are CPU work, not I/O.

| Sorted list | Order kept after restarting the app |
|---|---|
| ![](../sprint_4/evidence/miguel_purchases/01_sorted.png) | ![](../sprint_4/evidence/miguel_purchases/02_order_kept_after_restart.png) |

Logcat tag `WhyNotPurchases`: `MISS NONE`, `MISS HIGH_TO_LOW`, `MISS LOW_TO_HIGH`, then **`HIT HIGH_TO_LOW`** when going back to an order already computed ([log](../sprint_4/evidence/miguel_purchases/logcat_sort_cache.txt)).

Five unit tests in [`PurchasesControllerTest`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/test/java/com/example/whynotkotlin/controller/PurchasesControllerTest.kt) cover ordering, the cache hit, invalidation on a new list, saving and restoring the order per user, and loading and error states.

## What already existed in Sprint 3, named with the course's terms

- **Local storage (key-value):** the New Product draft in DataStore, per user, kept until the product is saved ([Sprint 3 wiki](../sprint_3/sprint_3_wiki.md)).
- **Concurrency:** coroutines with a cancellable `Job` (debounce of the draft writes) and fire-and-forget analytics.
- **Eventual connectivity:** Firestore's persistent cache configured at 50 MB, a purchase marked offline queued with "Pending sync", and create/edit/delete rejected offline with a message that keeps the input.
