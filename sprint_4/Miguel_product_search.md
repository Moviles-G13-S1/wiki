# Miguel: Global Product Search in Kotlin (Sprint 4 feature)

Miguel implemented Global Product Search in the Android app, the mirror of Juliana's Flutter feature. Users find any saved product across all their wishlists by name or brand, filter it by category and price range, and open its detail.

It supports the value proposition by making a growing list of saved products easy to find again, also offline.

| Strategy | Where it is used |
|---|---|
| Concurrency | Kotlin Flow pipeline: `debounce` + `mapLatest` (cancels stale searches) + filtering on `Dispatchers.Default` |
| Local storage | Room database with the user's products (offline search) and SharedPreferences with the search form |
| Caching | In-memory LFU cache of search results, invalidated when the product list or the user changes |
| Eventual connectivity | Local-first: the copy on the phone is searched at once, the live Firestore list replaces it; automatic recovery on reconnection |

## What the user sees

- A **Search products** button on the Wishlists screen opens the search.
- A field that matches product names and brands across every wishlist, case-insensitive.
- A category filter (all categories by default) and minimum / maximum price filters.
- **Clear filters**, a results counter (`2 of 6`) and results sorted by name, each with name, brand, category, price and a **Purchased** label. Tapping a result opens the existing Product Detail.
- "Enter a valid price range." when the minimum is above the maximum or a price cannot be read.
- Offline, a banner and "You can search downloaded products. Results may be outdated."

| Wishlists entry | Search | Query | Invalid range |
|---|---|---|---|
| ![](evidence/miguel_product_search/01_wishlists_entry.png) | ![](evidence/miguel_product_search/02_search.png) | ![](evidence/miguel_product_search/03_query.png) | ![](evidence/miguel_product_search/04_invalid_price_range.png) |

## Architecture (MVC)

View [`ProductSearchScreen`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/screens/search/ProductSearchScreen.kt) (only draws) and [`ProductSearchRoute`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/view/screens/search/ProductSearchRoute.kt) → Controller [`ProductSearchController`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/controller/ProductSearchController.kt) → Model [`ProductSearch`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/ProductSearch.kt) (pure filtering), [`SearchResultCache`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/SearchResultCache.kt) and the repositories [`RoomSearchProductStore`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/RoomSearchProductStore.kt) and [`SharedPreferencesSearchFilterStore`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/SharedPreferencesSearchFilterStore.kt). The products come from the existing `ProductRepository.observeProducts` listener.

## Concurrency: a Kotlin Flow pipeline

`ProductSearchController.searchState()` is a cold Flow that runs only while the screen collects it.

- **`debounce`**: the search waits 250 ms after the last keystroke, so typing "headphones" does not search ten times. An empty query searches at once.
- **`mapLatest`**: if a new keystroke arrives while a search is still running, the old one is cancelled; stale results never reach the screen.
- **`withContext(Dispatchers.Default)`**: filtering and sorting are CPU work and run on the default thread pool, never on the main thread.
- **`channelFlow`**: the copy on the phone (Room) and the live Firestore listener run concurrently; the phone copy is emitted first and the server list replaces it.
- **Fire-and-forget**: saving the list to Room and the form to SharedPreferences runs in the app scope in the background; the screen never waits for disk writes.
- `flatMapLatest` restarts the Firestore listener on **Refresh products** and on every reconnection.

Leaving the screen cancels the whole pipeline and closes the Firestore listener.

## Local storage

| What | Technology | Why |
|---|---|---|
| The user's products (id, name, brand, category, price, purchased, wishlist...) | **Room** (`whynot_search.db`, tables `search_product` and `search_sync`) | A list of structured rows replaced atomically each time the server confirms it: typed entities, a compile-time checked DAO and a `@Transaction` that deletes and inserts in one step, so a half-written list is never searched. Room runs its suspend queries on its own background executor. |
| The search form (query, category, min, max) | **SharedPreferences** (`whynot_search_filters`) | Four short strings per user are a key-value problem. The first read happens on `Dispatchers.IO`; writes use `apply()`, which writes the file in the background. |

Both are keyed by the user id, so two accounts on one phone never mix. Reopening the search, even after closing the app, restores the last query and filters.

## Caching: LFU (Least Frequently Used)

`SearchResultCache` keeps up to 32 results in memory, keyed by the validated criteria (normalized query, category, price range).

- A **hit** returns the stored list without filtering again; each hit increases the entry's use count.
- When full, the entry with the **fewest uses** is evicted (ties: the oldest). In a search screen users repeat the same few searches (a brand, a category) while typos are used once, so LFU keeps the popular searches and drops the typos first, even if a typo was the most recent.
- **Invalidation**: the results are valid for one user and one product list. When a product is saved, edited, purchased or deleted the listener emits a new list and the whole cache is emptied; signing out empties it too. A result computed for an old list can never be stored.

Logcat tag `WhyNotSearch` shows `MISS`, `PUT`, `HIT`, `EVICT` and `INVALIDATE` ([log](evidence/miguel_product_search/logcat_lfu_cache.txt)).

## Eventual connectivity

| Situation | Behavior |
|---|---|
| Online | The live Firestore list is searched; each list is saved to Room in the background. |
| Opening the search | The copy in Room is searched at once while Firestore answers. |
| Offline | Search and filters keep working over the products on the phone (Firestore's cache, or Room if that is empty). Banner and "Results may be outdated." |
| Offline after closing the app | The last query is restored from SharedPreferences and searched over the products in Room. |
| Offline with nothing saved | "No products available locally. Reconnect to download them." |
| A purchase marked offline in the results | "Showing local data; waiting for server confirmation." |
| Connection returns | The listener restarts automatically, the server list replaces the copy and the notices disappear; no user action needed. |
| The listener fails | The copy on the phone stays searchable; **Refresh products** retries. |

| Offline search | Offline after restart | Back online |
|---|---|---|
| ![](evidence/miguel_product_search/05_offline_search.png) | ![](evidence/miguel_product_search/06_offline_after_restart.png) | ![](evidence/miguel_product_search/07_back_online.png) |

On reconnection the log shows the new server list invalidating the cache ([log](evidence/miguel_product_search/logcat_reconnection.txt)).

## Verification

- 12 unit tests in [`ProductSearchControllerTest`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/test/java/com/example/whynotkotlin/controller/ProductSearchControllerTest.kt): filtering and sorting, invalid price ranges, LFU eviction and invalidation, debounce, Room copy offline, listener failure and refresh, automatic restart on reconnection, filters saved and restored per user, sign-out. The whole Kotlin suite passes.
- Tested on a Samsung Galaxy A21s: online search, offline with airplane mode, offline after force-closing the app, and reconnection.
