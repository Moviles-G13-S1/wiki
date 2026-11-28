# Local storage for Smart Recommendations (Sprint 3 correction)

In Sprint 3 the Smart Recommendation feature had caching but no local storage. Added [`LocalFileRecommendationStore`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/LocalFileRecommendationStore.kt), which keeps the last recommendation of each user as a JSON file, `files/recommendations/<uid>.json`.

| Aspect | Decision |
|---|---|
| Concurrency | Written on `Dispatchers.IO` to a temporary file that then replaces the old one, so an interrupted write never leaves a broken file |
| Use | [`RecommendationController`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/controller/RecommendationController.kt) uses it as the offline fallback after the in-memory cache, even after the app was closed |
| Why a file | One small document per user, read and replaced as a whole; key-value or SQL storage would add nothing |
| Cleanup | Deleted when a recommendation is saved, when the profile changes and on sign-out |
| Tests | `RecommendationFileStoreTest` |
