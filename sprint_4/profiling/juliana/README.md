# Sprint 4 – Micro-Optimization and Profiling

**Developer:** Juliana Durán López  
**Platform:** Flutter – iOS  
**Feature:** Global Product Search and Filters  
**Device:** iPhone 14  
**Date:** November 27, 2026  

---

## 1. Optimization Objective

The objective of this micro-optimization is to improve the computational efficiency of the Global Product Search feature.

The original implementation performed product filtering synchronously on the main UI thread whenever the search input changed. This resulted in repeated computations, even when users were still typing or searching for previously requested products.

Three optimization strategies were implemented:

- Background processing using isolates.
- Search input debouncing.
- Least Frequently Used (LFU) result caching.

The objective is to reduce unnecessary computations, decrease the accumulated filtering time, and prevent filtering operations from blocking the main UI thread.

## 2. Before Optimization

The original implementation filtered products directly on the main UI thread.

Its main characteristics were:

- Synchronous filtering.
- Filtering triggered by search input changes.
- No reuse of previously computed search results.
- No debounce mechanism.
- Filtering and UI operations competing for the same thread.

The baseline implementation corresponds to commit `7751365`.

### Profiling Evidence

![Before Optimization](./before.png)

[Before DevTools Recording](./before.json)

## 3. After Optimization

### 3.1 Isolates

Product filtering was moved to a background isolate using Flutter's `compute()` function.

This separates filtering computations from the main UI thread, allowing the application to continue handling user interactions and UI updates while search results are processed.

### 3.2 Debouncing

A 300 ms debounce interval was introduced.

Instead of triggering a filtering operation immediately after every character entered by the user, the application waits until the user pauses typing.

This reduces unnecessary intermediate computations.

### 3.3 LFU Caching

A Least Frequently Used (LFU) caching strategy was implemented to store previously computed search results in memory.

When a search is repeated, the application can retrieve its cached results instead of executing the filtering algorithm again.

The cache:

- Tracks the access frequency of each entry.
- Retains frequently requested search results.
- Evicts the least frequently used entries when capacity is reached.
- Invalidates results when the product dataset changes.
- Prevents the reuse of results across different user accounts.

### Profiling Evidence

![After Optimization](./after.png)

[After DevTools Recording](./after.json)

## 4. Experimental Methodology

Both implementations were evaluated using Flutter DevTools on the same physical device.

| Parameter | Configuration |
|---|---|
| Device | iPhone 14 |
| Operating system | iOS |
| Flutter version | 3.47.4 |
| DevTools version | 2.60.0 |
| Execution mode | Profile |
| Rendering engine | Impeller |
| Frame rate target | 60 FPS |
| Network connectivity | Online |
| Feature | Global Product Search |

The experiment consisted of manually performing the same sequence of searches in both implementations.

The sequence included repeated queries to evaluate the effectiveness of the caching strategy.

| Search number | Query |
|---:|---|
| 1 | AirPods |
| 2 | Apple |
| 3 | AirPods |
| 4 | Dior |
| 5 | AirPods |
| 6 | Apple |
| 7 | Dior |
| 8 | AirPods |
| 9 | Apple |
| 10 | AirPods |

Approximately two seconds were allowed between completed searches.

The profiling recordings were exported as JSON files and analyzed to extract filtering events, execution durations, thread information, and rendering metrics.

## 5. Results

### 5.1 Filtering Performance

| Metric | Before | After | Reduction |
|---|---:|---:|---:|
| Filtering executions | 87 | 10 | **88.51%** |
| Accumulated filtering time | 1.786 ms | 0.153 ms | **91.43%** |
| Average filtering duration | 0.02053 ms | 0.01530 ms | **25.47%** |
| Maximum filtering duration | 0.379 ms | 0.026 ms | **93.14%** |
| Main-thread filtering executions | 87 | 0 | **100%** |
| Background worker executions | 0 | 10 | — |

The percentage reduction was calculated using:

Reduction (%) = ((Before - After) / Before) × 100

The optimized recording contained substantially fewer filtering executions and a lower accumulated filtering duration.

### 5.2 Computational Efficiency

#### Filtering executions

| Version | Executions |
|---|---:|
| Before | 87 |
| After | 10 |

**Observed reduction: 88.51%.**

#### Accumulated filtering time

| Version | Duration |
|---|---:|
| Before | 1.786 ms |
| After | 0.153 ms |

**Observed reduction: 91.43%.**

These results are consistent with the expected behavior of debouncing and LFU caching, which reduce the need to repeatedly execute the filtering algorithm.

### 5.3 Concurrency and Thread Utilization

The exported timeline events were analyzed to identify the thread responsible for executing the `product_search_filter` operation.

| Property | Before | After |
|---|---|---|
| Event | `product_search_filter` | `product_search_filter` |
| Execution thread | `io.flutter.1.ui` | `DartWorker` |
| Thread ID | 259 | 47363 |
| Process ID | 2711 | 2657 |
| Main-thread executions | 87 | 0 |
| Background executions | 0 | 10 |
| Main-thread filtering percentage | 100% | 0% |

#### Before

    Main UI Thread
    ├── User interactions
    ├── Product filtering
    └── UI updates

#### After

    Main UI Thread
    ├── User interactions
    └── UI updates

    Background Isolate
    └── Product filtering

The profiling evidence confirms that all recorded filtering operations were successfully moved away from the main UI thread.

This represents a **100% reduction in recorded main-thread filtering operations**.

### 5.4 Rendering Performance

| Metric | Before | After | Change |
|---|---:|---:|---:|
| Average FPS displayed | 60 | 60 | Unchanged |
| Average UI frame time | 0.587 ms | 0.677 ms | +15.26% |
| Average raster frame time | 0.708 ms | 0.708 ms | +0.04% |
| Raster frame time (P95) | 1.193 ms | 1.139 ms | -4.53% |
| Maximum raster frame time | 4.950 ms | 2.049 ms | **-58.61%** |
| Recorded frames | 2,660 | 2,826 | — |
| Slow frames | 0 | 0 | Unchanged |

At 60 FPS, the available frame time budget is approximately 16.67 ms.

Both implementations remained below this threshold for all recorded UI and raster frame durations.

Although the average UI frame time increased, both implementations maintained a displayed average of 60 FPS, with no recorded slow frames.

The maximum observed raster frame duration decreased by 58.61%, while average raster performance remained approximately unchanged.

## 6. Analysis by Optimization Strategy

| Strategy | Observed result |
|---|---|
| Isolates | 100% reduction in recorded main-thread filtering operations |
| Debouncing and LFU | 88.51% fewer recorded filtering executions |
| Combined optimization | 91.43% lower accumulated filtering duration |
| Filtering execution | 25.47% lower average filtering duration |
| Rendering | 58.61% lower maximum observed raster duration |
| User experience | 60 FPS maintained, with no recorded slow frames |

The strongest improvement was observed in computational efficiency and thread utilization.

The reduction in filtering executions indicates that fewer redundant computations were performed, while the background isolate prevented the recorded filtering operations from occupying the main UI thread.

The experiment evaluates the combined implementation rather than measuring the individual performance contribution of each strategy.

## 7. Experimental Limitations

I performed both profiling experiments manually on my personal iPhone 14.

Although I followed the same search sequence and attempted to reproduce the same interactions and waiting times, small differences in typing speed, reaction time, and navigation were unavoidable.

As a result, the profiling recordings have different durations.

| Recording information | Before | After |
|---|---:|---:|
| Full timeline span | 84.94 s | 176.20 s |
| Recorded frame span | 53.21 s | 62.56 s |

The reported reductions in accumulated filtering time and execution count therefore represent observed differences between the exported recordings.

Additionally, the measured filtering duration corresponds to the execution of the filtering algorithm itself, rather than the complete response time experienced by the user.

Nevertheless, the profiling evidence directly verifies the relocation of filtering operations to a background worker and provides quantitative evidence of the reduction in recorded computations.

## 8. Conclusions

The profiling experiment demonstrates that the implemented micro-optimizations successfully changed how Global Product Search processes filtering operations.

The main results were:

- **88.51% fewer recorded filtering executions.**
- **91.43% lower accumulated filtering time.**
- **25.47% lower average filtering duration.**
- **93.14% lower maximum filtering duration.**
- **100% elimination of recorded filtering operations from the main UI thread.**
- **58.61% lower maximum observed raster frame duration.**
- **60 FPS maintained in both implementations.**
- **Zero recorded slow frames in both implementations.**

The combination of debouncing and LFU caching reduces redundant filtering computations, while isolates allow the remaining computations to execute independently of the main UI thread.

Although not every rendering metric improved, the optimized implementation maintained the application's frame rate while reducing the observed computational workload associated with product filtering.

The results support the effectiveness of the optimization strategies, particularly in preparing the feature to handle larger product datasets without requiring filtering operations to run on the main UI thread.

## 9. Source Code

### Before

[Baseline commit – Global Product Search](https://github.com/Moviles-G13-S1/whynot-front-flutter/commit/7751365)

### After

[Optimized implementation](https://github.com/Moviles-G13-S1/whynot-front-flutter/tree/feature/sprint3-4-juliana)

### Relevant Files

| File | Responsibility |
|---|---|
| `lib/controllers/product_search_controller.dart` | Product filtering and background isolate execution |
| `lib/controllers/product_search_result_cache.dart` | LFU caching and cache invalidation |
| `lib/views/screens/product_search_screen.dart` | Search interface, debouncing, and asynchronous result handling |

## 10. Profiling Files

| File | Description |
|---|---|
| [before.json](./before.json) | Original DevTools recording before optimization |
| [after.json](./after.json) | Original DevTools recording after optimization |
| [before.png](./before.png) | Before optimization performance and timeline |
| [after.png](./after.png) | After optimization performance and timeline |