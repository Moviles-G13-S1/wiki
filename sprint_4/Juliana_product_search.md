# Juliana: Global Product Search (Sprint 4 feature)

Juliana added Global Product Search to Flutter, allowing users to find products across all their wishlists without having to remember which wishlist contains a specific product.

This feature supports WhyNot's value proposition by making saved products easier to find, organize, and revisit in a centralized application.

See [Flutter PR #56](https://github.com/Moviles-G13-S1/whynot-front-flutter/pull/56).

| Strategy | Where it is used |
|---|---|
| Multithreading | Product filtering runs on a background isolate using `compute()` |
| Concurrency | 300 ms debouncing and asynchronous search result coordination |
| Local storage | Search filters are persisted per account using SharedPreferences |
| Caching | Previously computed search results are stored using LFU |
| Eventual connectivity | Server-confirmed product snapshots are stored in SQLite for offline search |
| Micro-optimization | Before-and-after profiling using Flutter DevTools |

## What the user sees

- A Global Product Search screen accessible from the Wishlists screen.
- A search field that matches product names and brands across all wishlists.
- A category filter.
- Minimum and maximum price filters.
- A Clear filters button.
- Search results displaying product information, including name, brand, category and price.
- Navigation to the existing Product Detail screen when a product is selected.
- Connectivity notices when product information comes from local storage.

The search is case-insensitive, and results are sorted alphabetically by product name.

### Visual evidence

| Wishlists entry | Global Product Search | Offline search |
|---|---|---|
| ![Wishlists](evidence/juliana_product_search/01_wishlists.PNG) | ![Search and filters](evidence/juliana_product_search/02_search_filters.PNG) | ![Offline search](evidence/juliana_product_search/03_offline_search.PNG) |

## Multithreading: background isolate

[ProductSearchController](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/0f60727ba7b821839771cff9e888cfc185d4ff53/lib/controllers/product_search_controller.dart) implements the filtering algorithm.

The controller receives a list of products and the selected search criteria, including the query, category, and price range.

The `filterAsync()` method uses Flutter's `compute()` function to execute a top-level filtering callback.

The callback receives product data and search parameters without accessing Firebase, widgets, or BuildContext.

On native Flutter platforms, the filtering and alphabetical sorting are performed on a background isolate rather than on the main UI thread.

On Flutter Web, `compute()` executes on the main event loop, so the background isolate benefit applies to native platforms.

## Concurrency: debouncing and asynchronous coordination

The [Product Search Screen](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/0f60727ba7b821839771cff9e888cfc185d4ff53/lib/views/screens/product_search_screen.dart) implements a 300 ms debounce interval using a Timer.

When the user types, the previous timer is cancelled and a new timer is started. Filtering is requested after the user pauses typing.

This avoids executing the filtering algorithm for every intermediate character.

The screen also reuses the active asynchronous search when the product dataset and search criteria have not changed, avoiding unnecessary work caused by widget rebuilds.

## Caching: Least Frequently Used (LFU)

[ProductSearchResultCache](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/0f60727ba7b821839771cff9e888cfc185d4ff53/lib/controllers/product_search_result_cache.dart) implements an in-memory LFU cache for search results.

- Search requests are identified by their normalized query and selected filters.
- A cache hit returns previously computed results.
- Each cache entry tracks its access frequency.
- When the cache reaches its capacity, the least frequently used entry is removed.
- If two entries have the same frequency, the oldest inserted entry is removed.
- Empty search results are also cached.
- The cache is invalidated when the product dataset changes or the active account changes.
- An older asynchronous search cannot repopulate an invalidated cache.

LFU was selected because users may repeatedly search for the same products, brands, or categories.

Unlike TTL, which expires entries according to time, LFU retains entries according to their access frequency.

## Local storage: SharedPreferences

[SearchFilterPreferences](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/0f60727ba7b821839771cff9e888cfc185d4ff53/lib/infrastructure/repositories/search_filter_preferences.dart) stores the user's search preferences using SharedPreferences.

The stored values are:

- Search query.
- Selected category.
- Minimum price.
- Maximum price.

Preferences are stored using a key associated with the authenticated user's UID.

This ensures that each account restores its own search preferences.

Writes are serialized to prevent rapid interactions or navigation between screen instances from producing inconsistent saved preferences.

The preferences are reloaded from persistent storage before being restored.

If reading or writing preferences fails, the user can continue using the search feature.

SharedPreferences was selected because these values are small UI preferences rather than complex relational data.

## Eventual connectivity

The feature stores the last server-confirmed product snapshot in SQLite.

[SqliteSearchProductStore](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/0f60727ba7b821839771cff9e888cfc185d4ff53/lib/infrastructure/repositories/sqlite_search_product_store.dart) manages the persistent product snapshots.

The existing local database schema was upgraded from version 4 to version 5 while preserving existing tables and data.

The search-specific product stream in [ProductController](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/0f60727ba7b821839771cff9e888cfc185d4ff53/lib/controllers/product_controller.dart) loads locally stored products and listens for updated Firestore information.

Only server-confirmed snapshots without pending writes replace the persistent local copy.

Snapshots are isolated by account, and the search snapshot is cleared when the user signs out.

| Situation | Application behavior |
|---|---|
| Online | Products are obtained from Firestore and filtered normally |
| Opening the search screen | A previously stored product snapshot can be displayed while newer information is loaded |
| Offline with local products | The user can continue searching and filtering available products |
| Offline without local products | The application explains that products must be downloaded after reconnecting |
| Cached information | The application indicates that local data is being displayed while waiting for server confirmation |
| Connection restored | The product subscription is restarted automatically |
| Product loading failure | The application displays an error or retains available local information |
| Manual refresh | The user can retry loading products |
| Invalid price range | A validation message is displayed |
| Filtering failure | An error message is displayed without closing the application |

Search computations do not require an internet connection when the necessary product information is available locally.

See the [offline search screenshot](evidence/juliana_product_search/03_offline_search.PNG).

## Micro-optimization

The original and optimized implementations were profiled using Flutter DevTools in profile mode on a physical iPhone 14.

| Metric | Before | After | Observed reduction |
|---|---:|---:|---:|
| Filtering executions | 87 | 10 | 88.51% |
| Accumulated filtering time | 1.786 ms | 0.153 ms | 91.43% |
| Average filtering duration | 0.02053 ms | 0.01530 ms | 25.47% |
| Maximum filtering duration | 0.379 ms | 0.026 ms | 93.14% |
| Main-thread filtering executions | 87 | 0 | 100% |

Both recordings maintained a displayed average of 60 FPS.

The complete experimental methodology, profiling recordings, screenshots, additional metrics and limitations are available in the [Micro-Optimization and Profiling Report](profiling/juliana/README.md).

## Verification and limits

- `flutter analyze` reported no issues.
- All 241 Flutter tests passed after integrating the latest master changes.
- Product filtering, LFU eviction, cache invalidation, account isolation, connectivity behavior, SQLite persistence and search preferences are covered by automated tests.
- LFU cache hits and misses were verified on a physical iPhone 14.
- Search preferences were verified after restarting the application.
- Offline search was manually tested on the physical device.
- Profiling confirmed that the recorded filtering operations moved from the UI thread to a background worker.
- Offline search depends on the availability of previously downloaded product information.
- Complete offline cold-start and reconnection behavior should be verified separately on the physical device.
- Kotlin mirror verification is pending.

## Related tests

- `test/product_search_controller_test.dart`
- `test/product_search_result_cache_test.dart`
- `test/product_search_connectivity_test.dart`
- `test/sqlite_search_product_store_test.dart`
- `test/search_filter_preferences_test.dart`