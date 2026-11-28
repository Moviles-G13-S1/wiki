# Martín: Store Directory by Category in Kotlin (Sprint 4 feature)

Martín Riveira implemented the Store Directory in the Android app. From Home, users can browse stores by category, check how far away they are, and open a store’s details. Santiago owns the Flutter counterpart.

The directory supports WhyNot’s value proposition by helping users go from an interest, such as fashion, to a store they can visit. If they lose connectivity on the way, they can still look up a previously loaded address.

| Strategy | Where it is used |
|---|---|
| Concurrency | A Kotlin Flow receives Firestore snapshots. Document mapping, sorting, and indexing run on `Dispatchers.Default`. |
| Local storage | Preferences DataStore saves the selected category per account. Firestore’s persistent cache keeps previously fetched store documents available offline. |
| Caching | An in-memory `DirectoryIndex` groups stores by category and indexes them by ID. Changing the filter reuses the sorted lists. |
| Eventual connectivity | The directory displays available local data while offline. Its active Firestore listener receives updates when connectivity returns. |

## What the user sees

- **Browse store directory** on Home opens an alphabetical list of stores.
- **All** shows the full directory. Selecting **fashion**, for example, shows stores tagged with that category.
- Each row displays the store name, categories, and a photo or category icon. **Show distance from me** requests approximate location permission. Users who decline can still browse and open stores.
- Tapping a store opens **Store details**, with its address, distance when available, and a **Visit website** button when the store has a valid link.
- Reopening the directory restores the account’s selected category. If that category is no longer in the catalog, the directory shows **All**.

<img width="337" height="701" alt="Screenshot 2026-11-27 190730" src="https://github.com/user-attachments/assets/90d64d68-5105-46e4-af22-b46207ca2b12" />
<img width="333" height="753" alt="image" src="https://github.com/user-attachments/assets/e2354c69-cc31-4a5f-ad8a-3acf9d694025" />
<img width="339" height="754" alt="image" src="https://github.com/user-attachments/assets/f7007cfd-434c-46dc-a5bb-acbd029ded72" />


## Architecture (MVC)

| Responsibility | Implementation |
|---|---|
| View and screen coordination | [`StoreDirectoryRoute.kt`][route] collects the catalog, handles the category selection and location permission, and renders either the directory or the selected store’s detail. |
| Navigation | [`HomeRoute.kt`][home] connects the Home button to the navigator. [`WhyNotNavGraph.kt`][navigation] registers the directory and detail destinations. Selecting a store passes its document ID to the detail route. |
| Model and data access | [`StoreDirectoryRepository.kt`][repository] reads the `stores` collection, maps documents to `DirectoryStore`, and builds the `DirectoryIndex`. [`AppDependencies.kt`][dependencies] supplies the directory and location repositories. |

## Concurrency: from Firestore to the screen

[`StoreDirectoryRepository.observe()`][repository] uses `callbackFlow` to turn Firestore listener callbacks into a flow the screen can collect.

- **`conflate()`** lets the collector process the latest pending snapshot if updates arrive faster than it can build the index.
- **`flowOn(Dispatchers.Default)`** moves document mapping, alphabetical sorting, and index construction off the UI thread.
- **`collectAsStateWithLifecycle()`** lets the screen collect updates while its lifecycle is active. When collection ends, `awaitClose` removes the Firestore listener.
- The location request runs in a separate coroutine. The directory can show the catalog while the device obtains a position.

## Local storage

| What | Technology | Why |
|---|---|---|
| Last selected category | Preferences DataStore, store `directory_filters`, key `category_$uid` | One category ID per account is enough to restore the filter after the app closes. Two users on the same phone can keep different selections. |
| Previously fetched store documents | Firestore persistent disk cache | The user can reopen cached store records and consult their addresses and categories after losing connectivity. |

For example, selecting **fashion**, closing WhyNot, and reopening it with the same account restores **fashion**. If the phone is offline, the directory applies that selection to the store records available on the device.

## Caching: indexes by category and store ID

[`DirectoryIndex`][repository] builds three structures from each Firestore snapshot:

| Structure | How the feature uses it |
|---|---|
| `all` | Holds the full store list sorted alphabetically by name. |
| `byCategory` | Supplies the already-sorted list for each category chip. Switching filters requires no new Firestore query. |
| `byId` | Retrieves a store’s details using the document ID passed through navigation. |

A store tagged with both **fashion** and **gifts** appears in both categories. If the same category is repeated within one document, the store appears only once in that category. Each new snapshot replaces the index so subsequent lookups use the updated catalog.

## Eventual connectivity

| Situation | Behavior |
|---|---|
| Online | The listener receives the catalog. If the first snapshot comes from the local cache, the screen shows “Checking for directory updates…”. |
| Offline after browsing | The screen shows “Offline · showing stores available on this device.” The user can switch categories and open cached store details. |
| Offline after closing the app | DataStore restores the account’s category, and Firestore supplies the store documents available on the device. |
| Offline with an empty local catalog | The directory shows “No stores saved on this device yet.” |
| Connection returns | The offline notice clears. The active listener receives fresh snapshots and updates the directory. |
| Listener fails | The screen displays the error. **Retry** starts a new collection. |

<img width="343" height="736" alt="image" src="https://github.com/user-attachments/assets/b9de90a6-f86e-4339-82d6-f49ff0407349" />
<img width="338" height="753" alt="image" src="https://github.com/user-attachments/assets/7678052d-81c3-48d2-8b2d-ee0af12c0921" />
<img width="340" height="748" alt="image" src="https://github.com/user-attachments/assets/70a20d63-f88d-4f78-b303-54e9f7cdb9fd" />


## Verification

- [`DirectoryIndexTest`][index-test] checks alphabetical ordering, category membership, duplicate category IDs, and lookup by store ID.
- The [Firestore directory rules test][rules-test] checks that signed-in users can list stores, signed-out list requests are rejected, and clients cannot create store records.
- Martín tested the directory on the Pixel 7 emulator. The walkthrough covered category filtering, opening store details, reopening the directory offline, and reconnecting.

## Micro-optimization: image memory and overdraw

[`StorePhoto()`][route] displays a **64 dp thumbnail** in each directory row and a **180 dp-high image** on the detail screen. The comparison build requests the original image size and enables crossfade. The Sprint 4 build lets Coil size the image for the component and disables crossfade for store photos.

The expected memory benefit comes from decoding fewer pixels for a small thumbnail. Disabling crossfade also removes the transition in which two images are drawn over the same area. The comparison uses the same physical phone, store photos, and scrolling sequence for both builds.

| Version | Peak process memory | GPU overdraw during image loading |
|---|---|---|
| Original-size image request, crossfade enabled | Pending measurement | Pending observation |
| Component-sized image request, crossfade disabled | Pending measurement | Pending observation |
