# Santiago: Stores view (Sprint 4 feature)

Santiago added **Your stores** to Flutter Home. It groups the signed-in user's saved products by the online store their link points to, so products scattered across many stores can be compared in one place. It pairs with his [Sprint 4 Business Question](Santiago_store_domains_BQ.md): both use the same link-to-store rule, so the app and the admin dashboard agree on which store a product belongs to. See [Flutter PR #48](https://github.com/Moviles-G13-S1/whynot-front-flutter/pull/48).

| Strategy | Where it is used |
|---|---|
| Multithreading | Every product snapshot is grouped on a background **isolate** |
| Local storage | The user's chosen store order is saved per account as a **JSON file** in the app's documents folder |
| Caching | Store logos and product images are **disk-cached**; the last server-confirmed grouping is kept as a device copy (in the app's existing SQLite database) that opens the view instantly |
| Eventual connectivity | Every connection case has a defined screen; see the table below |

The view was later profiled and micro-optimized: see [Stores view micro-optimizations](Santiago_stores_microoptimization.md).

## What the user sees

- **Your stores** ([`stores_screen.dart`](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/views/screens/stores_screen.dart)): the number of stores and how many products are linked, then one card per store with its logo, name, domain, product count, purchased count and the value still to buy. Stores are ordered by products, then value still to buy, then name. A footer counts the products without a usable store link.
- **Sort by**: Most products, Most to buy or A–Z. The choice is saved per account in a file (see *Local storage*).
- **Store page** ([`store_detail_screen.dart`](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/views/screens/store_detail_screen.dart)): the store's products with thumbnail, brand, price and purchased state. Tapping one opens the existing Product Detail.
- **Store of a product** ([`store_summary.dart`](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/models/store_summary.dart)): the registrable domain of `productUrl`, with the same suffix list and unusable-link rules as the backend metric; the Dart tests mirror the backend's normalization cases.
- **Store name**: the domain label ("cettire.com" → **Cettire**). A product brand is used only when it is the store itself ("goldengoose.com" + "Golden Goose" → **Golden Goose**, "ebay.com" + "eBay" → **eBay**), so a reseller is never named after the brands it sells. The client cannot read the `stores` collection, so it does not use the dashboard's seeded names.
- **Logo** ([`store_logo.dart`](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/views/widgets/store_logo.dart)): the store's site icon from Google's favicon service, on a rounded-square tile so square and transparent icons both look intentional. Only the store domain is sent, never the product link or user data. A store without an icon keeps its initial.

## Multithreading: grouping on a background isolate

The [StoresController](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/controllers/stores_controller.dart) listens to the user's products. For every snapshot it calls `groupOnBackgroundIsolate`, which runs the pure top-level `groupProductsByStore` through Flutter's `compute()`. Parsing every link, grouping by domain, naming, totalling and sorting therefore run on a separate Dart isolate, away from the UI event loop. The products and the result are plain immutable Dart objects that can cross the isolate boundary.

When several snapshots arrive quickly, each grouping gets a ticket, and only the **newest** result may replace what is on screen; a slower, older grouping is discarded. A test checks that the isolate and a direct call produce the same result for 500 products.

The grouper is injected (its default is the isolate) so tests can use a synchronous version. `compute()` was chosen over `Isolate.run` because it also works on Flutter Web, where it runs on the main thread; the isolate claim applies to iOS and other native targets.

## Local storage: the store order in a file

Santiago used SQLite for local storage in Sprint 3 ([Recently viewed](../sprint_3_corrections/Santiago_local_storage.md)), and SharedPreferences is already Juliana's. So the Stores view's Sprint 4 local storage is **file storage**.

- **What is saved.** A **Sort by** row (Most products · Most to buy · A–Z) orders the stores. The choice is saved for the signed-in account and restored on every visit, including offline and after the app is closed or updated.
- **Where.** [FileStorePreferencesStore](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/infrastructure/repositories/file_store_preferences_store.dart) writes one small JSON document per account to `Documents/stores_preferences/<uid>.json`, in the folder `path_provider` returns, using `dart:io`:

  ```json
  {"version":1,"userId":"<uid>","sort":"name","updatedAt":"2026-11-27T14:52:52.516264Z"}
  ```
- **Why a file.** It is a handful of fields, read once per visit and written only when the user changes them. A file needs no schema, table or migration, and it is removed with the app's data.
- **Safe writes.** Each write goes to `<uid>.json.tmp`, which then replaces the file, so a crash mid-write never leaves half a document. A missing or corrupt file, one written for another account, or an unknown value all read as "no preference": the default order.
- **Per account.** The file name comes from the UID, with anything outside `[A-Za-z0-9_-]` replaced, so a name cannot leave the folder. Each account has its own file, and the default order is used until that account chooses one.
- **No race.** If the user picks an order before the file has been read, their choice wins.
- **Web.** Web has no file system, so a conditional import ([factory](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/infrastructure/repositories/store_preferences_store_factory.dart)) leaves the order in memory there.

The [controller](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/controllers/stores_controller.dart) keeps the sorted list until the stores or the order change, so the [tile reuse](Santiago_stores_microoptimization.md) still works. See [Flutter PR #54](https://github.com/Moviles-G13-S1/whynot-front-flutter/pull/54).

## Device copy of the last grouping (SQLite)

- A new `store_summaries` table (`user_id` primary key, `computed_at`, JSON `payload`) lives in the existing `whynot_product_drafts.db`, owned by [WhyNotLocalDatabase](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/infrastructure/storage/whynot_local_database.dart). The schema moves from **v3 to v4**; the migration only adds the table, preserving Juliana's drafts and the Recently viewed history.
- [SqliteStoreSummaryStore](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/infrastructure/repositories/sqlite_store_summary_store.dart) keeps **one row per account** and replaces it on each write. A corrupt row is treated as a cache miss.
- **Only server-confirmed groupings are saved.** A grouping made from Firestore's offline cache is shown but never written, so the device copy is always the last state the server confirmed. Its `computed_at` is what the notices show as "Last updated".
- Rows are isolated by UID: another account never sees them.

## Caching

- On opening the view, the SQLite copy appears **immediately**, while Firestore and the isolate work; newer data then replaces it.
- Firestore's own offline persistence keeps the products themselves. A new `watchOwnerProducts` query listens with `includeMetadataChanges`, so the app knows whether an answer came from that cache or from the server, even when the list is empty, and receives the server's confirmation of cached data.
- Store logos and product thumbnails use `cached_network_image`, so images seen before stay visible offline.

## Eventual connectivity

The shared [ConnectivityStatus](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/controllers/connectivity_status.dart) reports the device transport. The view decides from it and from the query's cache state:

| Situation | What the user sees |
|---|---|
| Online | Stores grouped from server data; no notice |
| Opening the view | The device copy first, with "Saved information · Updating your stores. Last updated …", then the server data replaces it |
| Offline, Firestore cached the products | Stores from that cache: "You're offline · Showing your saved stores; they may be outdated. Last updated 2 h ago." with Try again |
| Offline, empty cache, device copy exists | The device copy, with the same notice |
| Offline, nothing stored at all | "Your stores will appear when you reconnect to Wi-Fi or mobile data" with Try again. An empty cache is never shown as "no products" |
| Changes not synced yet | "Your changes are still saving" |
| Refresh fails after stores loaded | Stores stay visible: "Couldn't refresh your stores" with Try again |
| Refresh fails with nothing loaded | An error message with Try again |
| Back online | The controller subscribes again; server data replaces the cache, is saved as the new device copy and the notice clears |
| Store page | Follows the same controller, so it updates with new products, reconnects and errors; it says so when the store no longer has products |
| Product Detail offline, product never loaded on this device | "This product isn't saved on this device yet. Connect to Wi-Fi or mobile data to see it." instead of "Product not found." |
| Logos and images offline | The disk cache, else the store's initial or a placeholder |
| Pull to refresh | Rechecks the connection and subscribes again |

## Verification and limits

- `flutter analyze` reports no issues and **192** Flutter tests pass. The 24 tests in [`stores_view_test.dart`](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/test/stores_view_test.dart) cover link normalization, naming, grouping, price format, isolate parity, the SQLite store and its v4 upgrade, every connectivity case in the controller (device copy first, cached results not saved, empty cache, offline without data, pending writes, failed refresh, out-of-order groupings, reconnect) and both screens.
- On the iPhone 17 Pro simulator against the production Firebase project `whynot-f4ae6`, the view showed **6 stores and 6 of 11 products linked**, with logos, and navigation from a store to Product Detail worked. Screenshots: [Home entry](evidence/stores_ios/01_home_your_stores.png), [Your stores](evidence/stores_ios/02_stores_online.png), [store page](evidence/stores_ios/03_store_detail.png), [Product Detail from a store](evidence/stores_ios/04_product_detail_from_store.png).
- **File storage, simulator**: choosing A–Z wrote `Documents/stores_preferences/<uid>.json`. After the app was terminated, relaunched and reinstalled with a new build, it opened with A–Z still applied. Choosing Most to buy rewrote the file. Screenshots: [A–Z chosen](evidence/stores_ios/05_sort_az_chosen.png), [A–Z restored after restart](evidence/stores_ios/06_sort_az_restored_after_restart.png), [Most to buy](evidence/stores_ios/07_sort_most_to_buy.png). [File contents](evidence/stores_ios/08_sort_preference_file.txt), with the UID redacted. Automated tests cover the JSON format, temp-file replacement, corrupt, foreign and unknown files, per-account isolation, path sanitizing, the read/choice race, and the chips reordering the list; with them the suite has **214** Flutter tests.
- The offline cases are covered by automated tests; they still need to be shown on a **physical iPhone** (airplane mode on, open Your stores and a store page, then reconnect).
- Products without a link, or with a short link, cannot be placed in their real store; they are counted apart.
- **Mirror**: the Kotlin app needs the same view; its owner is still to be agreed.
