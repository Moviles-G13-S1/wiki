# Miguel: micro-optimization of the Home load path (Android)

**Tool:** Android Studio Profiler — System Trace (*Capture System Activities*), recorded with Perfetto and opened in Android Studio, plus the app's own Home load measurement (the Sprint 4 Type 1 BQ).
**Device:** Samsung Galaxy A21s (SM-A217M, Android 12), same Wi-Fi, same account, debug build, five cold starts per version.

## 1. Instrumentation

To see the Home load path in the profiler, the app marks it with System Trace sections:

| Section | Code | Meaning |
|---|---|---|
| `WhyNot#appDependencies` | `WhyNotApplication.onCreate` | Building the dependency graph on the main thread at app start |
| `WhyNot#homeLoad` | `ScreenLoadController` | Home's load, the interval the Type 1 BQ records |
| `WhyNot#locationFix` | `AndroidLocationRepository.getCurrentLocation` | Waiting for the device position before asking for the nearest store. It runs on the repository's own thread, `WhyNotLocation`, so the Profiler draws it on one thread |

Logcat tags `WhyNotScreenLoad` and `WhyNotLocation` print the same durations for each run.

## 2. Finding the bottleneck

Home loads its nearby store and its recommendation in parallel. The nearby store first needs the device position, then calls `get_nearest_store`.

The trace of a cold start showed `WhyNot#homeLoad` still open after the 20 s capture, and the logs showed why: the **first location fix after the app starts** took 4–16 s, and Home ended right after it in every run. `AndroidLocationRepository` always asked Play Services for a *fresh* fix (`getCurrentLocation`), which waits for the fused provider's next update, even when the phone already knew a position from a few seconds or minutes earlier.

## 3. The optimization

In [`AndroidLocationRepository`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/AndroidLocationRepository.kt):

```kotlin
val location = withContext(locationThread) {          // thread "WhyNotLocation"
    Trace.beginSection("WhyNot#locationFix")
    try {
        val known = awaitTask(client.lastLocation)
        if (known != null && known.ageMillis() <= MAX_REUSE_AGE_MILLIS) {   // 5 minutes
            known                                   // reuse at once
        } else {
            awaitTask(client.getCurrentLocation(request, null)) ?: known ?: throw LocationUnavailableException()
        }
    } finally {
        Trace.endSection()
    }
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

Raw logs: [before](before_cold_starts.txt), [after](after_cold_starts.txt). The trace files are kept outside the wiki because of their size (about 30 MB each) and can be opened in Android Studio's Profiler (*Past Recordings*).

### Android Studio Profiler (System Trace)

The section in Android Studio's Profiler (**Capture System Activities**), process `com.example.whynotkotlin`, thread `WhyNotLocation`, one cold start each:

| Before: a new fix is requested | After: the recent known position is reused |
|---|---|
| ![Before](android_studio_before_locationFix.png) | ![After](android_studio_after_locationFix.png) |
| `WhyNot#locationFix` **58.82 ms** wall: **52.25 ms sleeping** (88.8 %), 6.57 ms running | `WhyNot#locationFix` **16.25 ms** wall: 10.05 ms sleeping, 6.2 ms running |

The thread states show what the optimization removes: almost all of the "before" time the thread is **sleeping, waiting** for Android to deliver a new position, while the CPU work is about the same in both (6.6 ms vs 6.2 ms). Reusing the recent position removes the wait, not computation. How long a new fix takes depends on when the fused provider delivers its next update: 51–75 ms in these recordings and 4–16 s in the five cold starts above.

## 5. A change that did not help, and why

The same traces show `WhyNot#appDependencies` taking about 980 ms on the main thread. Creating the controllers Home does not use (search, spending, pictures) and the OkHttp and Firebase Storage clients **lazily** changed it only from 992 ms to about 970 ms (−2 %). The trace explains it: 550 ms of that time is ART verifying 608 classes, because a debug build is not precompiled. That cost belongs to the build type, not to the code, so the lazy creation is kept as good practice but is not presented as the optimization.

## Limits

- Measured on a debug build; absolute times on a release build are lower, but the location wait does not depend on the build type.
- The remaining Home time is network (Cloud Functions), outside the app's control.
- A user who moved far in the last five minutes may see a store chosen from the previous position until the next load.
