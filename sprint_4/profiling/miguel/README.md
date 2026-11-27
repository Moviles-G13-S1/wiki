# Miguel: micro-optimization of the Home load path (Android)

**Tool:** Android System Trace (Perfetto, the engine behind the Android Studio Profiler's System Trace), plus the app's own Home load measurement (the Sprint 4 Type 1 BQ).
**Device:** Samsung Galaxy A21s (SM-A217M, Android 12), same Wi-Fi, same account, debug build, five cold starts per version.

## 1. Instrumentation

To see the Home load path in the profiler, the app marks it with System Trace sections:

| Section | Code | Meaning |
|---|---|---|
| `WhyNot#appDependencies` | `WhyNotApplication.onCreate` | Building the dependency graph on the main thread at app start |
| `WhyNot#homeLoad` | `ScreenLoadController` | Home's load, the interval the Type 1 BQ records |
| `WhyNot#locationFix` | `AndroidLocationRepository.getCurrentLocation` | Waiting for the device position before asking for the nearest store |

Logcat tags `WhyNotScreenLoad` and `WhyNotLocation` print the same durations for each run.

## 2. Finding the bottleneck

Home loads its nearby store and its recommendation in parallel. The nearby store first needs the device position, then calls `get_nearest_store`.

The trace of a cold start showed `WhyNot#homeLoad` still open after the 20 s capture, and the logs showed why: the **first location fix after the app starts** took 4–16 s, and Home ended right after it in every run. `AndroidLocationRepository` always asked Play Services for a *fresh* fix (`getCurrentLocation`), which waits for the fused provider's next update, even when the phone already knew a position from a few seconds or minutes earlier.

## 3. The optimization

In [`AndroidLocationRepository`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/AndroidLocationRepository.kt):

```kotlin
val known = client.lastLocation.await()
if (known != null && known.ageMillis() <= MAX_REUSE_AGE_MILLIS) {   // 5 minutes
    known                                       // reuse at once
} else {
    client.getCurrentLocation(request, null).await() ?: known ?: throw LocationUnavailableException()
}
```

A position the phone already knows from the last five minutes is reused instead of waiting for a new fix. The backend only picks the nearest of sixteen stores in the city, and that does not change in a few minutes; without a recent position, the app still asks for a fresh fix as before.

## 4. Results

| Metric (5 cold starts each) | Before | After | Change |
|---|---:|---:|---:|
| Location fix, average | 7 822 ms | 17 ms | −99.8 % |
| Location fix, worst | 15 770 ms | 21 ms | |
| **Home load time (BQ), average** | **8 744 ms** | **2 759 ms** | **−68 %** |
| Home load time, worst | 16 096 ms | 4 720 ms | −71 % |

![Before and after](before_after_chart.png)

System Trace of one cold start each ([summary](system_trace_summary.txt)):

| Section | Before | After |
|---|---:|---:|
| `WhyNot#locationFix` | still open when the 20 s trace stopped | 17.3 ms |
| `WhyNot#homeLoad` | still open when the 20 s trace stopped (logcat: 13 815 ms) | 1 842 ms |

Raw logs: [before](before_cold_starts.txt), [after](after_cold_starts.txt). The trace files are kept outside the wiki because of their size (26 MB and 13 MB) and can be opened in Android Studio or ui.perfetto.dev.

## 5. A change that did not help, and why

The same traces show `WhyNot#appDependencies` taking about 980 ms on the main thread. Creating the controllers Home does not use (search, spending, pictures) and the OkHttp and Firebase Storage clients **lazily** changed it only from 992 ms to about 970 ms (−2 %). The trace explains it: 550 ms of that time is ART verifying 608 classes, because a debug build is not precompiled. That cost belongs to the build type, not to the code, so the lazy creation is kept as good practice but is not presented as the optimization.

## Limits

- Measured on a debug build; absolute times on a release build are lower, but the location wait does not depend on the build type.
- The remaining Home time is network (Cloud Functions), outside the app's control.
- A user who moved far in the last five minutes may see a store chosen from the previous position until the next load.
