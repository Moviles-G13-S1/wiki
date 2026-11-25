


# Sprint 3 – App Implementation and Definition
ISIS-3510 Construcción de Aplicaciones Móviles · Team 13 – WhyNot
Corrections to the Sprint 2 deliverable are documented in [Sprint 2 – Corrections](../sprint_2_corrections/corrections_sprint_2.md). The original Sprint 2 page is unchanged.

Teams: Android (Kotlin) is Juan Felipe Sáenz, Miguel Velandia and Martín Riveira. iOS (Flutter) is Juliana Durán, Santiago Casasbuenas and Jerónimo Franco.

---

## GitHub Repositories

All repositories belong to **Moviles-G13-S1** and share the same Firebase backend and database.

| Repository | Description | Link |
|---|---|---|
| Flutter Frontend (iOS) | Mobile application developed in Flutter | [whynot-front-flutter](https://github.com/Moviles-G13-S1/whynot-front-flutter) |
| Kotlin Frontend (Android) | Native Android mobile application | [whynot-front-kotlin](https://github.com/Moviles-G13-S1/whynot-front-kotlin) |
| Backend | Firebase Cloud Functions, Firestore and business logic | [whynot-back](https://github.com/Moviles-G13-S1/whynot-back) |
| Admin Dashboard | Web analytics dashboard for business questions | [whynot-analytics-dashboard](https://github.com/Moviles-G13-S1/whynot-analytics-dashboard) |
| Wiki | Sprint documentation, technical strategies and evidence | [wiki](https://github.com/Moviles-G13-S1/wiki) |

---

## 1. Sprint 2 features and changes
All Sprint 2 features are part of this delivery. The changes made since the Sprint 2 page are listed in the corrections page linked above: MVC architecture, backend analytics behind `get_admin_analytics`, geolocation as the only sensor, admin screens removed from both apps, password rules, and the Flutter Save This Product flow.
| Sprint 2 improvement | Android (Kotlin) | iOS (Flutter) |
|---|---|---|
| Product creation requires an existing wishlist | Miguel | Juliana |
| Save This Product | Martín | Santiago |
| Password validation messages | Juan Felipe | Jerónimo |
| Emojis, icons and UI behavior | Miguel | Santiago |
| Recommendation and Nearby Store detail views | Martín | Jerónimo |
| Microphone removed | Miguel | Juliana |
| Admin screens removed | Juan Felipe | Santiago |
| Cross-platform functional testing | Martín | Juliana |
---
## 2. Eventual connectivity
### 2.1 Scenarios
| Scenario | Situation | Expected behavior |
|---|---|---|
| A | Connection lost while viewing existing data | The screen keeps the data that is already available and shows that it may be outdated. |
| B | Connection lost during product creation | The typed values are kept as a local draft. The draft is not shown as a saved product. The user can retry when the connection returns. |
| C | Smart or context-aware service unavailable | A specific error is shown, a previously cached result is shown when there is one, and a retry action is offered. |
| D | Connection restored | Stale information is refreshed, the pending operations that are explicitly supported are processed, and the confirmed result is shown. |

```mermaid
flowchart TD
    
U[User action] --> Q{Internet validated?}
    
Q -->|yes| B[Call Firebase / Cloud Function]
    
B -->|ok| OK[Show confirmed result]
    
B -->|network error| ERR[Keep the form, show a connection message]
    
Q -->|no| OFF[Do not call the backend]
    
OFF --> L{Local data available?}
    
L -->|yes| STALE[Show cached or draft data with an outdated notice]
    
L -->|no| MSG[Show a specific offline message and Retry]
    
STALE --> REC[Connection returns]
    
MSG --> REC
    
REC --> REF[Refresh stale data and ask the user to retry the blocked action]
```

Rationale. Firestore offers offline persistence, but it only covers reads and queued writes of documents. It does not keep a form draft, does not protect the Cloud Function calls (recommendations, nearby stores) and does not tell the user what is happening. For that reason each functionality defines its own behavior and message instead of relying only on the built-in persistence. Local drafts are never described as synchronized Firestore products.
### 2.2 Strategy per functionality

Android (Kotlin)
| Functionality | Owner | Offline behavior |
|---|---|---|
| Login, register and change password | Juan Felipe | The backend is not called without internet and an offline notice is shown. The typed fields are kept; passwords are kept only in memory. Firebase network errors show a "No connection" message without clearing the form. |
| Profile | Juan Felipe | The profile is served from the Firestore cache with an offline notice. Saving the profile is blocked while offline and the typed values are kept. |
| Smart recommendations | Juan Felipe | The last cached recommendation is shown as stale with a Retry action. It refreshes only when the connection returns. |
| Create product, product detail and purchases | Miguel | The New Product form is kept as a draft. Wishlists, products and purchases are available offline, and the pending states are shown. |
| Home | Martín | Home shows a specific offline message and keeps navigation to available wishlists and other screens. When no wishlists are available offline, the empty state says so. Nearby and personalized recommendations load independently. Saving a recommendation from Home is blocked without internet before creating a wishlist. |
| Nearby stores | Martín | No location/backend lookup starts while offline. The last available store is retained with an outdated notice and a Retry action. Without an available store, a specific offline message is shown. Home refreshes the smart sections when connectivity returns; Nearby still requires location permission. |

iOS (Flutter)
| Functionality | Owner | Offline behavior |
|---|---|---|
| Create product | Juliana | Product drafts are stored in SQLite, one per wishlist, and restored without internet. |
| Smart recommendations | Santiago | Home and the For you catalog retain the last nonempty result in memory and mark it outdated when offline or after a failed refresh, even beyond the normal cache TTL. Catalog details stay viewable, but Save needs a fresh backend eligibility check and is disabled offline. A reconnect refreshes mounted views; Check connection retries a stale offline signal. |
| Nearby stores | Santiago | A previously loaded store is shown as outdated only for the same user and a current location fix within 100 metres of the original fix. Otherwise the view shows a specific location, permission, or service error and a recovery action. Reconnection retries with a new location fix. |
| Login and registration | Jerónimo | Authentication error states for the cases without internet. |
| Home | Jerónimo | Home shows what is available and the state of each section. |
| Profile | Jerónimo | Profile recovery after a failed load or update. |

Note. On iOS the wishlist and product detail screens rely on Firestore persistence and do not have their own offline message.
### 2.3 Evidence

Android (Kotlin), Miguel. Samsung Galaxy A21s (SM-A217M) with the Demo account; airplane mode was switched on and off on the phone. All files are in [evidence/connectivity_android](evidence/connectivity_android/).

| Scenario | What the screenshots show | Screenshots |
|---|---|---|
| Reference | Online: Home with the nearby store and the recommendation, and the store detail. | <img src="evidence/connectivity_android/00_home_online.png" width="140" alt="00_home_online"> <img src="evidence/connectivity_android/01_home_online_nearby_and_recommendation.png" width="140" alt="01_home_online_nearby_and_recommendation"> <img src="evidence/connectivity_android/02_store_detail_online.png" width="140" alt="02_store_detail_online"> |
| A | Offline: Home keeps the wishlists and says that nearby stores and new recommendations need internet. Wishlists, Wishlist Detail, Purchases and Product Detail show the data saved on the phone with an offline notice. | <img src="evidence/connectivity_android/A1_home_offline.png" width="140" alt="A1_home_offline"> <img src="evidence/connectivity_android/A2_wishlists_offline.png" width="140" alt="A2_wishlists_offline"> <img src="evidence/connectivity_android/A3_wishlist_detail_offline.png" width="140" alt="A3_wishlist_detail_offline"> <img src="evidence/connectivity_android/A4_purchases_offline.png" width="140" alt="A4_purchases_offline"> <img src="evidence/connectivity_android/A5_product_detail_offline.png" width="140" alt="A5_product_detail_offline"> |
| B | Offline: New Product keeps the form as a local draft and Save reads "Save when back online". After force-closing the app the draft is restored ("We kept the product you were adding."). Creating a wishlist is refused with its own message. | <img src="evidence/connectivity_android/B1_new_product_offline_save_when_back_online.png" width="140" alt="B1_new_product_offline_save_when_back_online"> <img src="evidence/connectivity_android/B2_draft_restored_after_closing_app_offline.png" width="140" alt="B2_draft_restored_after_closing_app_offline"> <img src="evidence/connectivity_android/B3_new_wishlist_refused_offline.png" width="140" alt="B3_new_wishlist_refused_offline"> |
| C | Offline: the nearby store is the last one retrieved, marked as possibly outdated, with "Retry nearby stores". The recommendation is the cached one, "Saved recommendation, may be outdated", with Retry. | <img src="evidence/connectivity_android/C1_nearby_store_cached_with_retry.png" width="140" alt="C1_nearby_store_cached_with_retry"> <img src="evidence/connectivity_android/C2_recommendation_cached_with_retry.png" width="140" alt="C2_recommendation_cached_with_retry"> |
| D | A purchase marked offline shows "Waiting for connection to sync" and "Pending sync". After reconnecting, Home refreshes the nearby store and the recommendation, the queued purchase is confirmed and its pending labels disappear, and the draft kept offline is saved with Save Item (the price "180.000" is stored as 180000). | <img src="evidence/connectivity_android/D0_purchase_queued_offline.png" width="140" alt="D0_purchase_queued_offline"> <img src="evidence/connectivity_android/D0b_purchases_pending_sync.png" width="140" alt="D0b_purchases_pending_sync"> <img src="evidence/connectivity_android/D1_home_after_reconnecting.png" width="140" alt="D1_home_after_reconnecting"> <img src="evidence/connectivity_android/D2_nearby_and_recommendation_refreshed.png" width="140" alt="D2_nearby_and_recommendation_refreshed"> <img src="evidence/connectivity_android/D3_purchases_synced.png" width="140" alt="D3_purchases_synced"> <img src="evidence/connectivity_android/D4_purchase_confirmed.png" width="140" alt="D4_purchase_confirmed"> <img src="evidence/connectivity_android/D5_draft_kept_after_reconnecting.png" width="140" alt="D5_draft_kept_after_reconnecting"> <img src="evidence/connectivity_android/D6_save_enabled_after_reconnecting.png" width="140" alt="D6_save_enabled_after_reconnecting"> <img src="evidence/connectivity_android/D7_draft_saved_as_product.png" width="140" alt="D7_draft_saved_as_product"> |

**iOS (Flutter), Juliana, Santiago and Jerónimo.** The application was tested on a physical iPhone 16 running iOS 27.0.1. Connectivity was interrupted and restored to evaluate offline access, SQLite product draft persistence, cached recommendation and nearby-store behavior, and recovery after reconnection. All screenshots are in [evidence/connectivity_ios](evidence/connectivity_ios/).

| Scenario | What the screenshots show | Screenshots |
|---|---|---|
| Reference | Online: Home displays its normal content with internet connectivity, providing a reference for the offline scenarios. | <img src="evidence/connectivity_ios/00_home_online.PNG" width="140" alt="Home online"> |
| A | Offline: Home and Wishlist are opened after disconnecting the device. The screenshots document how previously available content and individual screen states behave without connectivity. | <img src="evidence/connectivity_ios/A1_home_offline.PNG" width="140" alt="Home offline"> <img src="evidence/connectivity_ios/A2_wishlist_offline.PNG" width="140" alt="Wishlist offline"> |
| B | Offline: The product creation form displays "You're offline", keeps the entered values editable, and disables Save Item. SQLite preserves the draft locally. When the user reopens the form, the previously entered information is restored without requiring an internet connection. | <img src="evidence/connectivity_ios/B1_product_form_offline.PNG" width="140" alt="Product form offline"> <img src="evidence/connectivity_ios/B2_draft_restored_offline.PNG" width="140" alt="Product draft restored offline"> |
| C | Offline: Smart Recommendations and Nearby Stores demonstrate how network-dependent services handle unavailable connectivity, using previously cached results when available or providing specific feedback and retry options. | <img src="evidence/connectivity_ios/C1_recommendation_offline.PNG" width="140" alt="Recommendation offline"> <img src="evidence/connectivity_ios/C2_nearby_store_offline.PNG" width="140" alt="Nearby Store offline"> |
| D | Reconnected: The New Product form detects connectivity recovery and enables Save Item again. The user can manually submit the locally stored draft to Firebase. The newly saved product is visible after successful creation. Home can also refresh network-dependent information after reconnection. | <img src="evidence/connectivity_ios/D1_connection_restored.PNG" width="140" alt="Connection restored"> <img src="evidence/connectivity_ios/D2_product_saved.PNG" width="140" alt="Product saved after reconnection"> <img src="evidence/connectivity_ios/D3_home_refreshed.PNG" width="140" alt="Home refreshed after reconnection"> |

**iOS implementation notes.** Unlike an automatic background synchronization queue, Juliana's product creation flow uses local draft persistence and an explicit retry after reconnection. SQLite retains unfinished input, while Firestore stores the confirmed product. The local draft is removed only after a successful remote save. This avoids presenting an unfinished draft as a synchronized product.

Santiago's recommendation and nearby-store behavior complements this approach by allowing network-dependent content to provide cached results or actionable error states, rather than leaving the user without feedback. The complete cache policy, four protected views, asynchronous code, tests and limitations are in [Santiago's caching and connectivity implementation](Santiago_caching_connectivity.md).


---
## 3. Functionalities and technical strategies
### 3.1 Features delivered
| Functionality | Android (Kotlin) | iOS (Flutter) |
|---|---|---|
| Authentication and profile | Juan Felipe, Miguel | Jerónimo, Santiago |
| Product creation and management | Miguel | Juliana |
| Wishlist management | Miguel, Juan Felipe | Juliana, Jerónimo |
| Smart recommendations | Juan Felipe, Miguel | Juliana, Santiago |
| Context-aware nearby stores | Juan Felipe, Miguel | Juliana, Jerónimo, Santiago (Flutter connectivity) |
| Home and navigation | Martín | Jerónimo |
| Analytics dashboard (Admin Web) | Shared backend and BQ owners | Shared backend and BQ owners |
### 3.2 Business questions of Sprint 3
These questions are different from the Sprint 2 ones. Each one is calculated in the shared backend behind `get_admin_analytics` and shown in the Admin Web. Types follow the course definition: Type 1 telemetry of the app, Type 2 direct improvement of the user experience, Type 3 new or updated features, Type 4 benefits from data, and Type * a combination.
| Owner | Platform | Business question | Type | Rationale |
|---|---|---|---|---|
| Juliana | iOS | Which core saving feature has the most saved records? (Create Wishlist, Add Product Manually or Save Recommended Product) | Type 3 | Shows which saving feature users rely on, to decide which one to improve. Backend metric `core_saving_features`. TODO(Juliana): confirm the type. |
| Jerónimo | iOS | How many errors does the app produce weekly? | Type 1 | Weekly error counts show the technical health of the app. Backend metric `weekly_app_errors` and Admin Web view are done. The error events written by the app are in PR #33, still open. |
| Santiago | iOS | What percentage of recommendations displayed on Flutter Home are opened in the recommendation detail view? | Type 3 | Measures detail-view usage after a visible Home card exposure. Backend metric `recommendation_home_opens`; see [counting contract and evidence](Santiago_home_recommendation_BQ.md). |
| Miguel | Android | How much money have users saved on the products they marked as purchased? | Type 2 | Users see the benefit of the app. The price paid is asked when marking a purchase. Backend metric `purchase_savings`. Details in [Miguel's BQ page](Miguel_money_saved_BQ.md). |
| Martín | Android | How often do users add a product manually? | Type 3 | The backend metric `manual_product_usage` reports manual entry as a percentage of classified current saved products, compared with saved recommendations. Admin Web shows the percentage, both counts and unclassified records. It uses the shared existing classification rules and excludes deleted products. It measures the composition of current saved products, not historical action frequency. |
| Juan Felipe | Android | What are the buying patterns of users based on the products they marked as purchased? | Type * (2 and 4) | Time to purchase and purchase hours help reminders (Type 2). Conversion, price and brands per category help stores and brands (Type 4). Backend metric `buying_patterns`. |
### 3.3 Technical strategy per member
| Member | Platform | Primary strategy | Main functionality |
|---|---|---|---|
| Juliana | iOS | Local storage | Products and wishlists |
| Santiago | iOS | Caching; additional local storage and isolate implementations | Recommendations, recently viewed history and profile photo |
| Jerónimo | iOS | Concurrency | Home and profile |
| Miguel | Android | Local storage | Products and wishlists |
| Juan Felipe | Android | Caching | Recommendations and images |
| Martín | Android | Concurrency | Home and navigation |

Eventual connectivity is shared by all members, according to the functionalities in section 2.2.

### 3.4 Local storage
Android (Kotlin), Miguel. Jetpack DataStore keeps the New Product form as a draft, associated with the current user. The draft is restored after restarting the app and is cleared when the product is saved. It is separate from the confirmed Firestore writes. Firestore persistent cache (50 MB) is configured in `AppDependencies` so wishlists, products and purchases can be read without internet.
iOS (Flutter), Juliana. SQLite (`sqflite`) keeps the product draft: name, brand, price, image URL and product URL, one draft per wishlist and per authenticated user (`SqliteProductDraftStore`). The draft is restored when the user returns and cleared after the product is created. A draft does not count as a saved product.
Santiago extends the **same SQLite database**, `whynot_product_drafts.db`, with a per-user **Recently viewed** recommendation history. The Sprint 3 v3 migration preserves draft rows while adding a history table. Up to five distinct opened catalog products remain available after restart, including offline; their saved display fields are marked potentially outdated and never grant Save without a fresh backend eligibility event. [Schema, flow and evidence](Santiago_local_storage.md).
Jerónimo's error events (BQ7) that cannot be sent are kept in a SQLite queue on iOS and sent later (PR #33, still open).
Why. A product form is long, and losing it because of a lost connection or a restart is the main frustration of the create-product flow. A small local store solves it without changing the Firestore data.
### 3.5 Multithreading
Android (Kotlin), Martín. In `view/screens/home/HomeRoute.kt`, `loadHome` starts the Nearby and recommendation operations as nested `async` coroutines inside `supervisorScope` and awaits their completion. Each operation calls its controller with `withContext(Dispatchers.IO)` and returns to the Main context provided by Compose to update its own loading, result and error state. The sections can display their results independently. Errors are handled within each operation and cancellation is rethrown. `HomeSmartSections.kt` runs this work in a `LaunchedEffect` keyed by location permission and connectivity; changing those keys or leaving the screen cancels the previous effect. On reconnection it requests a fresh recommendation and retries Nearby when location is allowed. Existing Firestore flows and the other members' repositories and cache remain in place.
iOS (Flutter), Jerónimo. Home and Profile load their independent sections without waiting for each other: each section is a `LiveSection` that subscribes to its own data and keeps its own loading, success and error state with its own retry. The profile photo is resolved without blocking the first profile result. The interface stays responsive while each section loads.
iOS (Flutter), Santiago. The recommendation and Nearby views use `FutureBuilder` for independent loading and error states. Their controllers use `Future` with `async`/`await` for network and location reads, Future handlers for completion and error handling, and streams/listeners for connectivity and recommendation invalidation. Concurrent identical recommendation requests share one in-flight Future. These are asynchronous I/O strategies. Separately, native Flutter `compute()` runs CPU-intensive profile-avatar decode, crop, resize and encode in a Dart isolate; Web uses picker bytes without a separate isolate. See the [asynchronous I/O walkthrough](Santiago_caching_connectivity.md#asynchronous-execution) and [isolate implementation and evidence](Santiago_profile_photo_isolate.md).
Why. A slow request in one section should not delay the rest of the screen.

### 3.6 Caching
Android (Kotlin), Juan Felipe. `RecommendationCache` is an Android `LruCache` per authenticated user (uid): at most 5 entries and a time to live of 30 minutes. It counts hits, misses, expirations and evictions, and writes them to Logcat with the tag `WhyNotCache`. `RecommendationController` reads the cache first. Without internet, or if the backend fails, it shows the last recommendation marked as stale with a Retry action, and it refreshes when the connection returns. The cache is invalidated when a recommendation is saved and when the profile is edited, and it is cleared on sign out.
Coil 3.2.0 loads images with a global memory cache (25% of the available memory) and a disk cache (50 MB). A custom User-Agent was needed because some image hosts blocked the default one.

iOS (Flutter), Santiago. The full recommendation catalog uses one per-user snapshot, fresh for five minutes (30 seconds when empty). A separate `LinkedHashMap` LRU retains display fields for the five most recently opened catalog products; Home's top pick has its own eight-entry LRU. Successful local product, wishlist, profile and recommendation-save changes invalidate affected entries. An expired nonempty result can remain as a visibly outdated, session-only fallback during connectivity failure, but it is not a fresh cache hit. A repeat product open still asks the backend to recheck eligibility and create a new saveable event. [Implementation and tests](Santiago_caching_connectivity.md).
The separate SQLite **Recently viewed** history persists display fields for five opened products across restarts; it does not persist the full catalog or LRU and never stores saveable event IDs. [Local storage implementation](Santiago_local_storage.md).
Why. The catalog is a database-backed Cloud Function response and users may reopen it repeatedly. The snapshot avoids repeated list requests; the five-product LRU accelerates detail display without treating an old save event as valid. Recommendation images still use `Image.network` with a fallback, so the recommendation feature does **not** claim a dedicated image-cache library. The profile photo uses `cached_network_image` separately.

---
## 4. Application sharing
| Task | Responsible |
|---|---|
| iOS real-device test and coordination with the TAs | Juliana |
| Android real-device test | Miguel, Martín |
| APK through Firebase App Distribution to the seven TAs | Juan Felipe |
| Message in the Microsoft Teams general channel | Juan Felipe (Android), Juliana (iOS) |
| Cross-platform regression testing | Juliana, Martín |
---
## 5. Who explains what
Every member explains the strategies of the other members of the same platform.

Android (Kotlin)
| Member | Own strategy | Also explains |
|---|---|---|
| Miguel | Local storage | Juan Felipe's caching and Martín's concurrency |
| Juan Felipe | Caching | Miguel's local storage and Martín's concurrency |
| Martín | Concurrency | Miguel's local storage and Juan Felipe's caching |

iOS (Flutter)
| Member | Own strategy | Also explains |
|---|---|---|
| Juliana | Local storage | Santiago's caching and Jerónimo's concurrency |
| Santiago | Caching | Juliana's local storage and Jerónimo's concurrency |
| Jerónimo | Concurrency | Juliana's local storage and Santiago's caching |

---

## 6. Collaboration and repository evidence

- **GitHub Project / Kanban board:** [Sprint 3](https://github.com/orgs/Moviles-G13-S1/projects/12), with the columns Todo, In Progress and Done. Closed issues move to Done automatically.
- **Milestones:** `Sprint 3` in [Kotlin](https://github.com/Moviles-G13-S1/whynot-front-kotlin/milestone/1), [Flutter](https://github.com/Moviles-G13-S1/whynot-front-flutter/milestone/1) and the [wiki](https://github.com/Moviles-G13-S1/wiki/milestone/2).
- **Issues:** one issue per member for each strategy, business question and pending task, assigned to its owner and linked to the pull request or commit that implements it.

## 7. Ethics Video
https://drive.google.com/file/d/1zeBaLRjMYudhvaYfgp-n9A8KCU74r1NW/view?usp=drive_link

