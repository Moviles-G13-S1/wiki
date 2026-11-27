# Santiago: Stores view micro-optimizations (Sprint 4)

Santiago profiled his [Stores view](Santiago_stores_view.md) on a physical iPhone and found two kinds of wasted work. **The same products were grouped again and again**: each grouping started a background isolate and rebuilt every store tile, even though the result never changed. **Product photos were decoded at full resolution**, thousands of pixels wide, for a 64 pt thumbnail. He fixed both with four small changes and measured each before and after. See [Flutter PR #50](https://github.com/Moviles-G13-S1/whynot-front-flutter/pull/50).

| Optimization | Measured with | Before | After |
|---|---|---|---|
| Reuse the grouping when a snapshot has the same products | VM timeline, profile build, iPhone | 4 groupings, 4 isolates, 8.2 ms | 1 grouping, 1 isolate, 1.2 ms |
| Reuse the same tile widgets while the stores are unchanged | VM timeline widget builds (DevTools "Track widget builds") | 30 `_StoreTile` builds | 6 |
| Decode product thumbnails to cover the box, not at full size | DevTools "Highlight oversized images" + image cache, simulator | 2696×1198 decode, +16,629 KB; cache 14.6 MB | 432×192 decode, +240 KB; cache 2.0 MB |
| Decode store logos at their drawn size | Same | 128 px icon for an 87 px box | 87 px |

## How it was measured

- **Profiling tool.** The Dart VM timeline, the data DevTools' Performance view shows, recorded from a **profile build** on Santiago's iPhone (iOS 27.2) connected by USB, against the production Firebase project `whynot-f4ae6`. Profile mode is the build Flutter recommends for performance work; it does not run on simulators.
- **Instrumentation.** Two timeline events were added to the [StoresController](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/controllers/stores_controller.dart): `Stores grouping` (an async task around each isolate grouping) and `Stores snapshot reused`. Widget builds were recorded with `ext.flutter.profileWidgetBuilds`, which is DevTools' "Track widget builds" switch. Both cost nothing in release builds.
- **Recorder.** A small [vm_service script](evidence/stores_microoptimization/tools/record.dart) polled the timeline every second, because the VM's ring buffer only kept about 19 seconds. It also recorded every isolate start. [summarize.py](evidence/stores_microoptimization/tools/summarize.py) counts the events, and [timeline.py](evidence/stores_microoptimization/tools/timeline.py) draws them.
- **Scenario, identical in both runs.** From Home: open **Your stores**, wait 3 s, **pull to refresh**, wait 3 s, open the first store, go back. The account has 11 products in 6 stores.
- **Images.** DevTools' "Highlight oversized images" (`debugInvertOversizedImages`) and the image cache size only exist in **debug** builds, so the image change was measured on the iPhone 17 Pro simulator with [images.dart](evidence/stores_microoptimization/tools/images.dart). The script clears `PaintingBinding.instance.imageCache` on Home, then reads `currentSizeBytes` after each screen.

## 1. Do not regroup identical snapshots

**Problem.** The view listens to Firestore with `includeMetadataChanges` (needed for its connectivity notices). So Firestore sends the **same products** again whenever only metadata changes: cache → server confirmation, pending writes confirmed, and every resubscription after Try again or pull to refresh. Each one was grouped on a new isolate and replaced the summary, rebuilding every tile.

**Fix.** [`storeGroupingKey`](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/models/store_summary.dart) records exactly the seven fields the grouping reads. Records compare by value, so the check is exact; a hash could collide. When the key equals the one the visible grouping came from, the controller reuses it instead of starting an isolate. A server confirmation only updates its date (`withComputedAt`), so "Last updated" and the device copy stay correct.

```dart
// lib/models/store_summary.dart
List<StoreGroupingKey> storeGroupingKey(List<Product> products) => [
  for (final p in products)
    (p.id, p.name, p.brand, p.price, p.imageUrl, p.purchased, p.productUrl),
];

// lib/controllers/stores_controller.dart (_group)
final key = storeGroupingKey(products);
final current = summary;
if (current != null && listEquals(key, _groupedKey)) {
  Timeline.instantSync('Stores snapshot reused', arguments: {...});
  result = fromCache ? current : current.withComputedAt(_now());
} else {
  final task = TimelineTask()..start('Stores grouping', arguments: {...});
  try {
    result = await _grouper((products: products, computedAt: _now()));
  } finally {
    task.finish();
  }
}
```

The connectivity rules from the feature still hold: an empty cache is checked first, a device copy is never treated as grouped products (`_groupedKey = null`), and only server-confirmed groupings are saved. The controller also no longer notifies listeners *before* grouping, which only caused an extra rebuild.

## 2. Reuse tile widgets while the stores are unchanged

**Problem.** The whole list sits in an `AnimatedBuilder` on the controller. Every notification (a notice appearing, "Last updated" changing, the server confirming) rebuilt all six tiles and their logos.

**Fix.** [StoresScreen](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/views/screens/stores_screen.dart) keeps the tile widgets it built for a `groups` list. Because of optimization 1, a reused grouping shares the same `groups` list, so the same widget instances are returned. Flutter skips rebuilding an element whose widget is identical. The notice above the list still updates.

```dart
List<Widget> _storeTiles(StoresController controller, List<StoreGroup> groups) {
  if (identical(groups, _tilesFor)) return _tiles;
  _tilesFor = groups;
  return _tiles = [for (final group in groups) ...[_StoreTile(...), const SizedBox(height: 10)]];
}
```

## Results on the iPhone (profile build)

![Timeline before and after](evidence/stores_microoptimization/iphone_timeline_before_after.png)

| Same scenario | Before | After |
|---|---|---|
| `Stores grouping` tasks (isolate groupings) | 4 (cache + server, twice) | **1** |
| Grouping isolates started (`groupProductsByStore`) | 4 | **1** |
| `Stores snapshot reused` | 0 | 3 |
| Time inside groupings | 8.16 ms | **1.16 ms** |
| `_StoreTile` builds (6 stores) | 30 | **6** |
| `StoreLogo` builds (6 tiles + store header) | 31 | **7** |
| `CachedNetworkImage` builds | 32 | **8** |

Raw data: [before summary](evidence/stores_microoptimization/iphone_profile_before.summary.json), [after summary](evidence/stores_microoptimization/iphone_profile_after.summary.json), and the full timelines ([before](evidence/stores_microoptimization/iphone_profile_before.trace.json.gz), [after](evidence/stores_microoptimization/iphone_profile_after.trace.json.gz); Chrome trace JSON that opens in [Perfetto](https://ui.perfetto.dev), with image URLs replaced by `<url>`).

## 3. Decode thumbnails to cover the box, not at full size

**Problem.** Product photos come from store websites. The Bombardier photo is **2696×1198**, and it was decoded in full for a 64 pt (192 px) thumbnail. DevTools flagged it and Flutter reported the extra memory:

> Image has a display size of 192×192 but a decode size of 2696×1198, which uses an additional 16629KB

![DevTools logging the oversized image](evidence/stores_microoptimization/devtools_oversized_image_before.png)

**A first attempt that was rejected.** `memCacheWidth: 192` decodes 192×85, but `BoxFit.cover` then stretches 85 px over a 192 px box, and the photo is visibly **blurry** (middle image below). `memCacheWidth`/`ResizeImage` can fix only one side, which suits `contain` but not `cover`.

**Fix.** [`CoverResizeImage`](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/views/widgets/cover_resize_image.dart) wraps the `CachedNetworkImageProvider`, so the disk cache and offline behavior are unchanged. It asks the decoder for a size whose **shorter side** equals the box, keeping the aspect ratio; smaller images are decoded as they are.

```dart
({int width, int height}) coverDecodeSize(int width, int height, int box) {
  final shortest = math.min(width, height);
  if (shortest <= box) return (width: width, height: height);
  final scale = box / shortest;
  return (
    width: math.max(box, (width * scale).round()),
    height: math.max(box, (height * scale).round()),
  );
}
// 2696×1198 in a 192 px box → 432×192
```

![Before, width-only, after](evidence/stores_microoptimization/thumbnail_before_widthonly_after.png)

*Left: before (inverted and flipped by DevTools' oversized-image highlight). Middle: `memCacheWidth` only, blurry. Right: cover decode, sharp.*

| Simulator, debug, same steps | Before | After |
|---|---|---|
| Decode size of the thumbnail | 2696×1198 | **432×192** |
| Extra memory reported by Flutter | 16,629 KB | **240 KB** |
| Image cache after the store page | 14,614,756 B (14.6 MB) | **1,972,596 B (2.0 MB)** |

Logs: [before](evidence/stores_microoptimization/image_cache_before.txt), [after](evidence/stores_microoptimization/image_cache_after.txt). Screens: [before, highlighted](evidence/stores_microoptimization/store_page_before_highlighted.png), [after](evidence/stores_microoptimization/store_page_after.png). The 240 KB that remains is the part `cover` crops; Flutter still highlights it because its threshold is 128 KB, but any smaller decode would make the photo blurry again.

## 4. Logos and smaller details

- [StoreLogo](https://github.com/Moviles-G13-S1/whynot-front-flutter/blob/master/lib/views/widgets/store_logo.dart) decodes the 128 px favicon at the size it is drawn: `decodeWidthFor(size * 0.72, devicePixelRatio)`, which is 87 px on a 3× screen. Favicons are square, so one side is enough. The gain per logo is small (about 64 KB → 30 KB) and below Flutter's highlight threshold, so it shows only in the cache total.
- The price formatter's `RegExp` is compiled once instead of on every tile build.

## Verification and limits

- `flutter analyze` reports no issues and **202** Flutter tests pass. New tests cover:
  - a cache → server confirmation that groups once, still saves the device copy and leaves `groups` identical;
  - a refresh with unchanged products that needs no grouping;
  - a changed price that is grouped again;
  - a device copy that is never reused as grouped products;
  - identical tile widgets across a notice change. This test fails when the memoization is removed.
  - `coverDecodeSize`, including the measured 2696×1198 photo;
  - `CoverResizeImage` decoding a real 400×200 PNG to 100×50 for a 50 px box.
- The iPhone "after" run was recorded before the thumbnail provider changed from `memCacheWidth` to `CoverResizeImage`. That change only affects how the store page decodes its image, not groupings or tile builds. The image numbers come from the final code.
- The isolate timings are single runs with 11 products: they show the work removed, not a benchmark. With more products, each avoided grouping saves more, because parsing, sorting and copying grow with the list.
- Frame times were not compared. The two runs were different lengths and rendered other screens, so whole-app frame totals are not a fair comparison; the counts above are.
