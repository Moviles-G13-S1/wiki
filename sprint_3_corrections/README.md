# Sprint 3 corrections: Santiago's additional strategies

The original [Sprint 3 wiki](../sprint_3/sprint_3_wiki.md) records the initial delivery. These pages document Santiago's subsequent Flutter implementations:

| Strategy | Contribution |
|---|---|
| [Local storage](Santiago_local_storage.md) | **Recently viewed** recommendations persist in the existing SQLite draft database after a v3 schema migration. This is separate from the in-memory recommendation catalog and detail LRU described in the original wiki. |
| [Isolate](Santiago_profile_photo_isolate.md) | Native Flutter `compute()` processes selected profile photos into avatar thumbnails on a separate Dart isolate. The recommendation and connectivity Futures remain asynchronous I/O, while Web uses the picker bytes without an isolate. |

The original [caching and connectivity page](../sprint_3/Santiago_caching_connectivity.md) predates these additions. Its statement that the recommendation caches do not survive termination still applies to the full catalog and detail LRU; the new **Recently viewed** SQLite history does survive. Its statement that Santiago's recommendation and connectivity paths do not use an isolate still applies to those paths; the new isolate processes profile photos.

## Miguel (Android)

| Strategy | Contribution |
|---|---|
| [Concurrency, local storage and caching in Purchases](Miguel_purchases_strategies.md) | Purchases is now computed off the main thread (`Flow` + `flowOn(Dispatchers.Default)`), remembers each user's order in DataStore and memoizes each computed order in an `ArrayMap`. Sprint 4's [Global Product Search](../sprint_4/Miguel_product_search.md) adds Room, SharedPreferences, an LFU cache and a Flow pipeline of its own. |

## Jerónimo (Flutter)

| Strategy | Contribution |
|---|---|
| [Local storage in files](Jeronimo_profile_drafts.md) | Edit Profile persists unsent, account-scoped drafts in JSON files on native platforms, with restoration, discard and confirmed-save cleanup. Browser review uses a separate localStorage adapter. |
| [Concurrency and connectivity](Jeronimo_home_profile.md) | Home's ongoing profile and wishlist Streams load and emit independently, with isolated retries and cancellation. This existing Stream strategy is separate from the teammates' listed one-shot Future strategies. |
