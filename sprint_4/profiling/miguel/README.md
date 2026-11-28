# Micro-optimization of the Home load path (Android)

**Platform:** Kotlin – Android · **Feature:** Home (nearby store) · **Device:** Samsung Galaxy A21s (SM-A217M, Android 12) · **Date:** November 27, 2026

## 1. Scenario and tool

Android Studio Profiler → **Capture System Activities (System Trace)**, debug build. Same scenario before and after:

1. Close the app completely.
2. Open it: Home loads its nearby store and its recommendation.
3. Wait until both sections have loaded.

The wait for the device position is marked as a trace section, `WhyNot#locationFix`, on the location repository's own thread, `WhyNotLocation`, so the Profiler shows exactly how long Home waits for it. Logcat (`WhyNotLocation`, `WhyNotScreenLoad`) prints the same times, and the Home load time is the Sprint 4 Type 1 BQ.

## 2. Problem found

Home cannot ask the backend for the nearest store until it knows where the phone is. `AndroidLocationRepository` always asked Play Services for a **new** position (`getCurrentLocation`), which waits until the fused location provider delivers its next update, even when the phone already knew a position from a few seconds or minutes earlier.

After a cold start that wait took up to 16 s on the test phone, and Home finished right after it every time: the location wait, not the network, was what made Home slow.

## 3. The optimization

A position the phone already knows from the last five minutes is reused at once; only without a recent one does the app ask for a new fix. The backend picks the nearest of sixteen stores in the city, and that does not change in a few minutes.

Code: [`AndroidLocationRepository.kt`](https://github.com/Moviles-G13-S1/whynot-front-kotlin/blob/main/app/src/main/java/com/example/whynotkotlin/model/repositories/AndroidLocationRepository.kt).

**Before**

```kotlin
// always waits for the next location update
val location = client.getCurrentLocation(request, null).await()
    ?: client.lastLocation.await()
    ?: throw LocationUnavailableException()
```

**After**

```kotlin
val location = withContext(locationThread) {            // thread "WhyNotLocation"
    Trace.beginSection("WhyNot#locationFix")
    try {
        val known = awaitTask(client.lastLocation)
        if (known != null && known.ageMillis() <= MAX_REUSE_AGE_MILLIS) {   // 5 minutes
            known                                        // reused at once
        } else {
            awaitTask(client.getCurrentLocation(request, null)) ?: known ?: throw LocationUnavailableException()
        }
    } finally {
        Trace.endSection()
    }
}
```

## 4. Results

Android Studio Profiler, `WhyNot#locationFix` on thread `WhyNotLocation`, one cold start each:

| | Before | After |
|---|---|---|
| Wall duration | 58.82 ms | 16.25 ms |
| Sleeping (waiting for the position) | 52.25 ms (88.8 %) | 10.05 ms |
| Running (CPU work) | 6.57 ms | 6.2 ms |

| Before | After |
|---|---|
| ![Before](android_studio_before_locationFix.png) | ![After](android_studio_after_locationFix.png) |

The CPU work is the same in both; what disappears is the **waiting**. How long a new position takes depends on when the fused provider delivers its next update: in that recording it arrived in 59 ms, but in five cold starts measured with Logcat it took from 35 ms to 16 s:

| 5 cold starts (Logcat) | Before | After |
|---|---|---|
| Location wait, average | 7,822 ms | 17 ms |
| Home load time (BQ), average | 8,744 ms | 2,759 ms |
| Home load time, worst | 16,096 ms | 4,720 ms |

Raw logs: [before](before_cold_starts.txt), [after](after_cold_starts.txt).

## Limits

- Debug build; absolute times are lower in a release build, but the location wait does not depend on the build type.
- The rest of Home's time is network (Cloud Functions), outside the app's control.
- A user who moved far in the last five minutes may see a store chosen from the previous position until the next load.
