# Sprint 4 – App Implementation and Definition
ISIS-3510 Construcción de Aplicaciones Móviles · Team 13 – WhyNot

Corrections to the Sprint 3 deliverable are documented in [Sprint 3 – Corrections](../sprint_3_corrections/README.md). The original [Sprint 3 page](../sprint_3/sprint_3_wiki.md) is unchanged.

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

## 1. Features from Sprint 2 and Sprint 3 [0 points]

All Sprint 2 and Sprint 3 features are part of this delivery. Changes made because of the Sprint 3 oral exam feedback:

| Change | Android (Kotlin) | iOS (Flutter) | Details |
|---|---|---|---|
| Local storage for Smart Recommendations | Juan Felipe | – | [Recommendation local storage](../sprint_3_corrections/Juan_Felipe_recommendation_local_storage.md) · [Monthly Spending page, Sprint 3 correction](Juan_Felipe_monthly_spending.md#sprint-3-correction-local-storage-for-smart-recommendations) |
| Concurrency, local storage and caching in Purchases | Miguel | – | [Purchases strategies](../sprint_3_corrections/Miguel_purchases_strategies.md) |
| Recently viewed recommendations in SQLite | – | Santiago | [Local storage](../sprint_3_corrections/Santiago_local_storage.md) |
| Profile photo processed on an isolate | – | Santiago | [Isolate](../sprint_3_corrections/Santiago_profile_photo_isolate.md) |
| Offline store card and nearest-store lookup cache on Home | Martín | – | Users can save a nearby store’s details as a text file in Downloads. An eight-slot memory cache reuses recent lookups for the same account, category and location. Kotlin unit tests and debug build passed. |
| Cache for product categories (20-minute TTL) | – | Juliana | |
| Independent Home/Profile Stream loads, connectivity recovery and unsent Profile drafts in files | – | Jerónimo | [Concurrency and connectivity](../sprint_3_corrections/Jeronimo_home_profile.md) · [Draft file storage and Stream evidence](../sprint_3_corrections/Jeronimo_profile_drafts.md) |

---

## 2. Value proposition [10 points]

*Justify that the value proposition is delivered, based on the implemented features, the implemented business questions, the revenue model and the collected data, and compare the first value proposition with the final app.*

### 2.1 Value proposition as first described

From the [Sprint 1 report](../sprint_1/Sprint1/sprint_1.md#2-problem-solution-value-proposition-and-revenue-model): *WhyNot is the one place to save anything you're interested in buying, from any store, and get told the moment it is actually worth buying.* It replaces screenshots, open tabs and forgotten carts with a single list, independent of store or category.

### 2.2 Features that deliver it

| Part of the value proposition | Features that deliver it (see [5a](#5a-features-delivered)) |
|---|---|
| One place to save anything, from any store | Wishlists and product creation (Sprint 2); pictures from any store link or from the gallery (Sprint 4); Global Product Search & Filters across all wishlists (Sprint 4). |
| Going back to the store to buy | Store link on every product (Sprint 2); context-aware nearby stores (Sprint 3); Store Directory by category and **Your stores**, the saved products grouped by the online store they come from (Sprint 4). |
| Deciding when a purchase is worth it | Smart recommendations (Sprint 3); marking purchases with the price paid and the money saved (Sprint 3); Monthly Spending Summary by month and category (Sprint 4). |
| Trust and access | Authentication and profile (Sprint 2); biometric unlock / Face ID (Sprint 4); offline access in every feature (eventual connectivity, section [5c](#5c-eventual-connectivity-strategies)). |

### 2.3 Business questions and collected data

| Business question | What it shows about the value proposition | Collected data (Admin Web) |
|---|---|---|
| Home load time per platform (Miguel) | Whether the first screen is fast enough to be the daily entry point (Android average 1.72 s after the optimization). | [Admin Web](evidence/miguel_home_load_time/admin_web_home_load_time.jpg) |
| Errors vs. saved products (Juliana) | Whether technical problems reduce how much users save. | [Correlation overview](evidence/juliana_bq_dashboard/01_dashboard_overview.png) · [Business insight](evidence/juliana_bq_dashboard/02_business_insight.png) |
| Online stores in saved products (Santiago) | That users really save from many different stores, and which stores matter for partnerships. | [Overview](evidence/stores_dashboard/01_online_stores_overview.png) · [Ranking](evidence/stores_dashboard/02_online_stores_ranking_detail.png) |
| Products unpurchased for 30+ days (Martín) | How many saved products wait a long time before being bought: the moment where reminders or deals add value. | [BQ page](Martin_unpurchased_for_30_days_BQ.md#admin-web) |
| Nearby store detail opens per week (Juan Felipe) | Whether users use the bridge from the list to a physical store. | [Admin Web](evidence/juan_felipe_nearby_bq/01_admin_web_nearby_detail_opens.png) |
| Saved products missing an image or product link (Jerónimo) | Whether saved items contain the information needed to recognize them and return to the store. | [Product completeness BQ and Admin Web](Jeronimo_product_completeness_BQ.md#admin-web) |

The Sprint 2 and Sprint 3 BQs (saved products per user, recommended saves, purchases by category, money saved, buying patterns) remain in the same Admin Web and complete the picture of how products move from saved to purchased.

### 2.4 Revenue model

The [Sprint 1 revenue model](../sprint_1/Sprint1/sprint_1.md#2-problem-solution-value-proposition-and-revenue-model) keeps saving free and earns money around the moment a saved item is bought:

| Revenue stream (Sprint 1) | What the final app already supports |
|---|---|
| Affiliate commissions | Every product keeps its store link and the app sends the user back to the store to buy; the store-domains BQ identifies which stores generate the most saved products, which is the starting point for affiliate agreements. |
| WhyNot Plus (paid tier) | The features a premium tier would extend already exist: monthly spending by category, purchase history and money saved. |
| Sponsored deals | Recommendations, nearby stores and the store directory are the surfaces where clearly labeled sponsored stores would appear. |

### 2.5 First description vs. final app

| Promised in Sprint 1 | Final app | Comment |
|---|---|---|
| Save products from any store in one place | Delivered | Wishlists, products from any link or the gallery, global search. |
| Price tracking and price-drop / target-price notifications | Replaced | The team prioritized what happens around the purchase: the saved price, the price paid, the money saved and the monthly spending, instead of automatic price checks and push notifications. |
| Know when a purchase is worth it | Delivered in a different way | Recommendations, nearby stores, money saved and the monthly spending summary help the user decide and review each purchase. |
| Return directly to the product page | Delivered | Store link per product, nearby stores and store directory. |
| Free core, revenue around purchases | Kept, ready for affiliates | The core stays free; store links and store-domain data are the base for affiliate agreements. |

**Value proposition of the final app.** WhyNot is the one place to save anything you want to buy, from any store, find it again in seconds, go back to the store (online or nearby) when it is time to buy, and see what was saved and spent once it is bought, also without connection.

---

## 3. Micro-optimization strategies [40 points]

*Design, implement and justify micro-optimizations; show their impact with a profiling tool, with before and after logs or screenshots and the code that supports them.*

| Member | Platform | What was optimized | Tool | Before / after and code |
|---|---|---|---|---|
| Juliana | iOS | Search filtering (isolate, debounce, LFU) | Flutter DevTools | [Profiling](profiling/juliana/README.md) · [Product Search](Juliana_product_search.md#micro-optimization) |
| Miguel | Android | Home load path | Android Studio Profiler (System Trace) | [Profiling](profiling/miguel/README.md) |
| Martín | Android | Image memory and overdraw in the Store Directory | Android Studio Memory Profiler and Android Debug GPU Overdraw | [Store Directory](Martin_store_directory.md#micro-optimization-image-memory-and-overdraw) |
| Juan Felipe | Android | Monthly Spending: allocations and recompositions | Android Studio Profiler (Java/Kotlin allocations) | [Profiling](profiling/juan_felipe/README.md) |
| Santiago | iOS | Stores view: identical Firestore snapshots regrouped on new isolates, store tiles rebuilt on every notification, product photos decoded at full size | Dart VM timeline (DevTools Performance, profile build on iPhone 15) · DevTools "Highlight oversized images" and image cache | [Micro-optimizations](Santiago_stores_microoptimization.md): 4 → 1 groupings, 30 → 6 tile builds, thumbnail decode 2696×1198 → 432×192 (image cache 14.6 MB → 2.0 MB) · [Flutter PR #50](https://github.com/Moviles-G13-S1/whynot-front-flutter/pull/50) |
| Jerónimo | iOS / Flutter (measured on Web) | Home/Profile: avoid unnecessary rebuilds with selective listeners and stable widgets | Dart Timeline → Chrome User Timing, Flutter Web profile build | [Profiling](profiling/jeronimo/README.md): greeting 12 → 0 on unrelated updates; measured Profile builds 96 → 0 on metadata-only updates |

---

## 4. New views [15 points]

| Member | Platform | View | Page |
|---|---|---|---|
| Juliana | iOS | Search Results | [Global Product Search](Juliana_product_search.md) |
| Santiago | iOS | Stores view | [Stores view](Santiago_stores_view.md) |
| Jerónimo | iOS / Flutter | Category Spending Detail (from Monthly Spending Summary) | [Monthly Spending](Jeronimo_monthly_spending.md#what-the-user-sees) |
| Miguel | Android | Search Results | [Global Product Search](Miguel_product_search.md) |
| Martín | Android | Store Directory / Store detail | [Store Directory](Martin_store_directory.md) |
| Juan Felipe | Android | Category Spending Detail | [Monthly Spending](Juan_Felipe_monthly_spending.md#what-the-user-sees) |

---

## 5. Functionalities and design details [0 points – required for grading]

### 5a. Features delivered

| Functionality | Sprint | Android (Kotlin) | iOS (Flutter) | Pages |
|---|---|---|---|---|
| Authentication and profile | 2 | Juan Felipe, Miguel | Jerónimo, Santiago | [Sprint 2](../sprint_2/) |
| Product creation and management | 2 | Miguel | Juliana | [Sprint 2](../sprint_2/) |
| Wishlist management | 2 | Miguel, Juan Felipe | Juliana, Jerónimo | [Sprint 2](../sprint_2/) |
| Smart recommendations | 3 | Juan Felipe, Miguel | Juliana, Santiago | [Sprint 3](../sprint_3/sprint_3_wiki.md#31-features-delivered) |
| Context-aware nearby stores | 3 | Juan Felipe, Miguel | Juliana, Jerónimo, Santiago | [Sprint 3](../sprint_3/sprint_3_wiki.md#31-features-delivered) |
| Home and navigation | 3 | Martín | Jerónimo | [Sprint 3](../sprint_3/sprint_3_wiki.md#31-features-delivered) |
| Global Product Search & Filters | 4 | Miguel | Juliana | [Miguel](Miguel_product_search.md) · [Juliana](Juliana_product_search.md) |
| Store Directory by Category (iOS: Your stores, by online store) | 4 | Martín | Santiago | [Martín](Martin_store_directory.md) · [Santiago](Santiago_stores_view.md) |
| Monthly Spending Summary | 4 | Juan Felipe | Jerónimo | [Juan Felipe](Juan_Felipe_monthly_spending.md) · [Jerónimo](Jeronimo_monthly_spending.md) |
| Biometric unlock / Face ID | 4 | Juan Felipe | Juliana | [Juan Felipe](Juan_Felipe_biometric_unlock.md) · [Juliana](Juliana_face_id.md) |
| Picture links and gallery photos | 4 | Juan Felipe | - | [Juan Felipe](Juan_Felipe_picture_links_and_gallery.md) |



### 5b. Business questions of Sprint 4

These questions are different from the Sprint 2 and Sprint 3 ones. Each one is calculated in the shared backend behind `get_admin_analytics` and shown in the Admin Web.

| Owner | Platform | Business question | Type | Rationale | Page |
|---|---|---|---|---|---|
| Miguel | Android | What is the average loading time of the Home screen per platform? | Type 1 | Measures app performance; Home is the first impression of the app. | [Home load time](Miguel_home_load_time_BQ.md) |
| Juliana | iOS | Is there a relationship between the number of errors a user experiences and the number of products they save? | Type * (1 + 2) | Crosses technical errors with saving behavior. | [Errors vs. saved products](Juliana_errors_vs_products_BQ.md) |
| Martín | Android | How many saved products have stayed unpurchased for more than 30 days? | Type 2 | Shows how many saved items stay pending a month after being added. | [Unpurchased 30+ days](Martin_unpurchased_for_30_days_BQ.md) |
| Santiago | iOS | Which online stores (link domains) appear most in saved products? | Type 4 | Data a partner store or brand would value. | [Store domains](Santiago_store_domains_BQ.md) |
| Juan Felipe | Android | How many users open a nearby store's detail per week? | Type 3 | Shows whether the nearby-store feature is actually used each week. | [Nearby detail opens](Juan_Felipe_nearby_detail_opens_BQ.md) |
| Jerónimo | iOS / Flutter | What percentage of saved products are missing an image or a product link? | Type 2 | Identifies missing product information affecting recognition and returning to the store; measures presence only. | [Product completeness](Jeronimo_product_completeness_BQ.md) |

### 5c. Eventual connectivity strategies

| Member | Feature | Where it is explained |
|---|---|---|
| Juliana | Product Search · Face ID | [Product Search](Juliana_product_search.md#eventual-connectivity) · [Face ID](Juliana_face_id.md#eventual-connectivity) |
| Santiago | Stores view | [Stores view](Santiago_stores_view.md#eventual-connectivity) |
| Jerónimo | Monthly Spending Summary · Category Spending Detail | [SQLite fallback, offline notices and automatic read recovery](Jeronimo_monthly_spending.md#eventual-connectivity) |
| Miguel | Product Search | [Product Search](Miguel_product_search.md#eventual-connectivity) |
| Martín | Store Directory | [Store Directory](Martin_store_directory.md#eventual-connectivity) |
| Juan Felipe | Monthly Spending | [Monthly Spending](Juan_Felipe_monthly_spending.md#eventual-connectivity) |

### 5d. Local storage strategies

| Member | Feature | Strategy | Where it is explained |
|---|---|---|---|
| Juliana | Product Search | SharedPreferences | [Product Search](Juliana_product_search.md#local-storage-sharedpreferences) |
| Santiago | Stores view | File storage: the chosen store order, one JSON file per account (`path_provider` + `dart:io`) | [Stores view](Santiago_stores_view.md#local-storage-the-store-order-in-a-file) |
| Jerónimo | Monthly Spending | SQLite (`sqflite`): account-scoped purchased records and synchronization metadata, schema v6 | [Local storage](Jeronimo_monthly_spending.md#local-storage-sqlite) |
| Miguel | Product Search | Room + SharedPreferences | [Product Search](Miguel_product_search.md#local-storage) |
| Martín | Store Directory | Preferences DataStore + Firestore cache | [Store Directory](Martin_store_directory.md#local-storage) |
| Juan Felipe | Monthly Spending | SQLite (SQLiteOpenHelper) | [Monthly Spending](Juan_Felipe_monthly_spending.md#local-storage) |

### 5e. Multi-threading strategies

| Member | Feature | Strategy | Where it is explained |
|---|---|---|---|
| Juliana | Product Search | Background isolate + debounce | [Isolate](Juliana_product_search.md#multithreading-background-isolate) · [Concurrency](Juliana_product_search.md#concurrency-debouncing-and-asynchronous-coordination) |
| Santiago | Stores view | Grouping on a background isolate | [Stores view](Santiago_stores_view.md#multithreading-grouping-on-a-background-isolate) |
| Jerónimo | Monthly Spending | Flutter `compute`: grouping, sorting and totals on a native background isolate; web uses the main event loop | [Concurrency](Jeronimo_monthly_spending.md#concurrency-background-isolate) |
| Miguel | Product Search | Kotlin Flow pipeline (`debounce`, `mapLatest`, `Dispatchers.Default`) | [Product Search](Miguel_product_search.md#concurrency-a-kotlin-flow-pipeline) |
| Martín | Store Directory | Flow from Firestore, mapping and indexing on `Dispatchers.Default` | [Store Directory](Martin_store_directory.md#concurrency-from-firestore-to-the-screen) |
| Juan Felipe | Monthly Spending | Parallel `async` on IO, nested `async` on Default | [Monthly Spending](Juan_Felipe_monthly_spending.md#concurrency) |

### 5f. Caching strategies

| Member | Feature | Strategy | Where it is explained |
|---|---|---|---|
| Juliana | Product Search | LFU cache | [Product Search](Juliana_product_search.md#caching-least-frequently-used-lfu) |
| Santiago | Stores view | Disk image cache for logos and thumbnails (`cached_network_image`) + device copy of the last server-confirmed grouping (SQLite) | [Stores view](Santiago_stores_view.md#caching) · [Device copy](Santiago_stores_view.md#device-copy-of-the-last-grouping-sqlite) |
| Jerónimo | Monthly Spending | Six-entry in-memory LRU by month, with snapshot invalidation and shared pending workers | [Caching](Jeronimo_monthly_spending.md#caching-lru-in-memory) |
| Miguel | Product Search | LFU cache | [Product Search](Miguel_product_search.md#caching-lfu-least-frequently-used) |
| Martín | Store Directory | Indexes by category and store ID | [Store Directory](Martin_store_directory.md#caching-indexes-by-category-and-store-id) |
| Juan Felipe | Monthly Spending | `SparseArrayCompat` by month | [Monthly Spending](Juan_Felipe_monthly_spending.md#caching) |

---

## 6. Real devices

| Platform | Device | Tested by |
|---|---|---|
| Android | Samsung Galaxy A21s | Miguel |
| Android | Samsung Galaxy A35 | Juan Felipe |
| Android | Samsung Galaxy A35 | Martín |
| iOS | iPhone 14 | Juliana |
| iOS | iPhone 15 (iOS 27.2) | Santiago |
| iOS | Physical-device model not provided; iPhone validation remains pending. Current profiling evidence is Flutter Web on Windows / Chrome. | Jerónimo |


---
## 7. Ethics Video
https://youtu.be/t65mB-n25Vo

