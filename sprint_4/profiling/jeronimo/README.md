# Jerónimo: avoid unnecessary rebuilds in Home / Profile

**Platform delivered:** Flutter (iOS app). **Platform measured:** Flutter Web on
Windows, Chrome 158. **Build:** profile. **Date:** November 28, 2026.
This is browser evidence for shared Flutter widget code, not an iPhone run.

## 1. Problem and objective

Home's greeting listened to every profile event, including age, photo and
Firestore metadata changes that did not affect its first-name text. Profile
had one `AnimatedBuilder` listening to the profile and connectivity around its
entire scroll view. A connection notification reconstructed the form, buttons
and avatar even though their displayed values had not changed.

The optimization limits each subscription to the immutable values consumed by
its subtree. This targets repeated UI work, rather than network latency or the
time required to load Home (a separate teammate's optimization).

## 2. Before and after code

Baseline: Flutter commit [`a7e2ab5`](https://github.com/Moviles-G13-S1/whynot-front-flutter/commit/a7e2ab5861519dc6103bea5dabedd94d95c7afe8).
The baseline includes the same opt-in profiling probes as the optimized build;
the probes do not alter subscription behavior. The original instrumentation
diff is retained in [baseline_instrumentation.patch](baseline_instrumentation.patch).

Before, Profile recreated all of its content on either notification:

```dart
AnimatedBuilder(
  animation: Listenable.merge([loads.profile, connectivity]),
  builder: (context, _) => SingleChildScrollView(
    child: Column(children: [
      ProfileDataNotice(...), ProfileAvatar(...),
      ProfileValue(label: 'Email', value: profile.email),
      ProfileValue(label: 'Age', value: profile.age.toString()),
      // The other fields and actions were rebuilt here too.
    ]),
  ),
)
```

After, a selector compares the selected value using `==` before calling
`setState`. Each field selects its string; the avatar selects its photo path;
the notice selects a record of connectivity/cache/pending/error flags. Home
selects `(firstName, failedWithoutPreviousData)`.

```dart
void _changed() {
  final next = widget.select();
  if (next == _value) return;
  setState(() => _value = next);
}

SelectedListenableBuilder<String>(
  listenable: section,
  select: () => section.visibleSnapshot.data?.email ?? '',
  builder: (context, email, _) => ProfileValue(label: 'Email', value: email),
)
```

Profile's top-level selector only switches between loading, error, empty and
ready states. In the ready state it returns the same `_ProfileContent` instance
through `child`. Static password/actions widgets have `const` constructors and
sit outside dynamic field builders. The city label separately selects the
resolved city name and error state. No external state-management package was
introduced, and `LiveSection`, repositories and backend behavior are unchanged.

The avatar's existing reconnect listener remains active: it may legitimately
rebuild to retry its image after connectivity returns. Avoiding rebuilds must
not suppress that recovery or real changes to name, age, city or photo path.

Source in branch `perf/home-profile-selective-rebuilds`:

- [Home](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/perf/home-profile-selective-rebuilds/lib/views/screens/home_screen.dart).
- [Profile](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/perf/home-profile-selective-rebuilds/lib/views/screens/profile_screen.dart).
- [SelectedListenableBuilder](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/perf/home-profile-selective-rebuilds/lib/views/widgets/selected_listenable_builder.dart).
- [Opt-in probes](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/perf/home-profile-selective-rebuilds/lib/controllers/rebuild_trace.dart).

## 3. Profiling tool and controlled scenario

The profiler data is the browser **User Timing** timeline. Dart's
`Timeline.instantSync` emits real `PerformanceMark` entries in Flutter Web;
`TimelineTask` emits `PerformanceMeasure` entries around the scenario phases.
These entries are the User Timing events that Chrome DevTools Performance can
display. They are exported from `window.performance.getEntries()` together with
build counters from the same probes. They are **not CPU-sampling profiles**.

The independent entry point
[`tool/home_profile_benchmark.dart`](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/perf/home-profile-selective-rebuilds/tool/home_profile_benchmark.dart)
mounts the real Home and Profile widgets with in-memory repositories, one
synthetic profile and no Firebase, image-download or GPS requests. The app's
normal entry point does not import this harness.

Both builds use the same harness, dataset, browser, viewport, probes and phase
order. They run sequentially. Before each phase, restore the baseline profile
and online status and wait for two frames; warmup builds are excluded.

| Phase (on each screen) | Events |
|---|---|
| `unrelated_age` | 12 different ages, same name and other profile fields |
| `metadata` | 12 alternating cache/pending flags, same display fields |
| `connectivity` | 12 alternating offline/available signals, same profile |
| `name` | 12 alternating first names, same other fields |

That is 48 updates per screen, 96 in total. After each event, the harness waits
for a frame and adds an 80 ms pacing delay. This prevents event coalescing from
being mistaken for an improvement. Frame scheduling/background-tab throttling
can extend the delay substantially, so the exported elapsed phase durations
are retained for transparency but **are not used as build-time results**.

## 4. Results

<!-- RESULTS_START -->
| Screen / scenario | Before | After | Reduction |
|---|---:|---:|---:|
| Home / unrelated_age | 12 | 0 | 100.0% |
| Home / metadata | 12 | 0 | 100.0% |
| Home / connectivity | 0 | 0 | — |
| Home / name | 12 | 12 | 0.0% |
| Profile / unrelated_age | 96 | 12 | 87.5% |
| Profile / metadata | 96 | 0 | 100.0% |
| Profile / connectivity | 96 | 6 | 93.8% |
| Profile / name | 96 | 0 | 100.0% |

Across these selected probes, the measured calls changed from **420 to 30** (92.9% fewer). This is not a count of all app builds. Home still updates its greeting for all twelve actual first-name changes. In Profile, age changes rebuild the Age value twelve times while the other fields remain stable. Metadata updates rebuild the notice, which is outside this probe set. Connectivity changes retain six avatar builds for the six offline-to-online recoveries. The Profile/name row does not count the selected name Text widget; its visible updates are verified by the regression test, so zero in that row does not mean the name stopped updating.
<!-- RESULTS_END -->

![Build calls before and after, generated from original logs](before_after_builds.png)

The instrumented set is Home's greeting builder, Profile's content builder,
`ProfileAvatar.build`, and each `ProfileValue.build`. The table counts only
these probes, not every widget in Flutter. Initialization is excluded. A zero
means that an instrumented subtree did not rebuild during that phase; notices
and legitimately changed name text can still update outside this measured set.

The key checks are that Home's unrelated updates stop rebuilding the greeting,
Profile's unchanged fields stop rebuilding, and real changes still render.
The reconnect-driven avatar builds are intentionally retained.

## 5. Original logs, derived evidence and reproduction

| File | Role |
|---|---|
| [before_user_timing.json](before_user_timing.json) | Original browser export before optimization |
| [after_user_timing.json](after_user_timing.json) | Original browser export after optimization |
| [comparison.json](comparison.json) | Derived per-phase counts |
| [results-table.md](results-table.md) | Derived Markdown table |
| [before.trace.json](before.trace.json), [after.trace.json](after.trace.json) | Converted original User Timing timestamps in Chrome trace format |
| [before_after_builds.png](before_after_builds.png) | Generated comparison figure, not a DevTools screenshot |
| [summarize.py](summarize.py) | Validates counters against raw timeline marks, then generates evidence |

The converted traces can be opened in a compatible trace viewer, such as
Perfetto. They contain only the exported User Timing events, not CPU stacks,
renderer frames or the full Chrome Performance recording.

From the Flutter repository, with the baseline commit available locally:

```powershell
python tool/build_rebuild_benchmarks.py
python -m http.server 8090 --bind 127.0.0.1 --directory build
```

The build script temporarily instruments the three baseline files, compiles
the reference, and restores the optimized files in a `finally` block. It then
compiles the optimized build with identical instrumentation.

Open `http://127.0.0.1:8090/profiling-before/` and then
`http://127.0.0.1:8090/profiling-after/`. For each, enable Flutter accessibility,
press **Run scenario**, wait until **Export measurements** becomes enabled,
then export. Use a fresh page for each recording so timeline entries from
previous runs are not accumulated. Save the two JSON files alongside this
document and run:

```powershell
python summarize.py --plot
```

`--plot` requires matplotlib; all validation and trace/table generation use the
Python standard library. The script asserts that every reported per-phase
counter equals the count of corresponding marks inside that phase's measured
time window in the original browser log. Marks emitted during screen transitions
outside those windows are excluded even if they still carry the previous label.

## 6. Verification and limits

- `flutter analyze --no-pub`: no issues. Full Flutter suite: **256 tests pass**.
- Normal `flutter build web --no-pub --no-wasm-dry-run`: successful, without the
  profiling define. Both instrumented profile builds also compile successfully.
- New regression tests verify unchanged widget instances after irrelevant
  updates, first-name changes, real age/city/name updates, offline and pending
  notices, errors with last-known data, and selector listener cleanup.
- This measures a repeatable synthetic workload on Flutter Web. The code is
  shared with iOS, but the counts/timings are not iPhone measurements. No device
  performance claim or iOS profiling screenshot is implied.
- Connectivity events are controlled signals, not a physical Wi-Fi test.
  Persistence/network latency, cold start and image memory are outside scope.
- We report removed build work. No FPS increase, frame-time improvement,
  battery saving or whole-app speedup is inferred from these counters.
- Probes are enabled only with `--dart-define=PROFILE_REBUILDS=true`. The normal
  build uses the constant-false path. No production user data is recorded.
