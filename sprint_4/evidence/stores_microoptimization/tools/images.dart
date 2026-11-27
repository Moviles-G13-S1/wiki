// dart run bin/images.dart <ws-uri> reset|stats
import 'dart:io';
import 'package:vm_service/vm_service.dart';
import 'package:vm_service/vm_service_io.dart';

Future<void> main(List<String> args) async {
  final service = await vmServiceConnectUri(args[0]);
  final vm = await service.getVM();
  final main = vm.isolates!.firstWhere((i) => i.name!.contains('main'));
  final isolate = await service.getIsolate(main.id!);
  final lib = isolate.libraries!.firstWhere(
      (l) => l.uri == 'package:flutter/src/painting/binding.dart');
  Future<String> eval(String expr) async {
    final r = await service.evaluate(main.id!, lib.id!, expr);
    return r is InstanceRef ? (r.valueAsString ?? r.kind ?? '?') : '$r';
  }
  if (args[1] == 'reset') {
    await eval('PaintingBinding.instance.imageCache.clear()');
    await eval('PaintingBinding.instance.imageCache.clearLiveImages()');
    await service.callServiceExtension('ext.flutter.invertOversizedImages',
        isolateId: main.id, args: {'enabled': 'true'});
    stdout.writeln('reset done; oversized images highlighted');
  } else if (args[1] == 'plain') {
    await service.callServiceExtension('ext.flutter.invertOversizedImages',
        isolateId: main.id, args: {'enabled': 'false'});
    stdout.writeln('highlight off');
  } else {
    final bytes = await eval('PaintingBinding.instance.imageCache.currentSizeBytes');
    final count = await eval('PaintingBinding.instance.imageCache.currentSize');
    final live = await eval('PaintingBinding.instance.imageCache.liveImageCount');
    stdout.writeln('{"cacheBytes": $bytes, "cachedImages": $count, "liveImages": $live}');
  }
  await service.dispose();
}
