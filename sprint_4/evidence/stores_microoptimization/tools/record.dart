// Records a profile-mode timeline from a running Flutter app, polling the VM's
// ring buffer every second so nothing is overwritten during a long scenario.
// dart run bin/record.dart <ws-uri> <out-prefix> <stop-file>
import 'dart:convert';
import 'dart:io';
import 'package:vm_service/vm_service.dart';
import 'package:vm_service/vm_service_io.dart';

Future<void> main(List<String> args) async {
  final service = await vmServiceConnectUri(args[0]);
  final out = args[1];
  final stop = File(args[2]);
  final vm = await service.getVM();
  final main = vm.isolates!.firstWhere((i) => i.name!.contains('main'));
  final isolateStarts = <String>[];
  service.onIsolateEvent.listen((e) {
    if (e.kind == EventKind.kIsolateStart) isolateStarts.add(e.isolate?.name ?? '?');
  });
  await service.streamListen(EventStreams.kIsolate);
  await service.setVMTimelineFlags(['Dart', 'Embedder', 'GC']);
  await service.callServiceExtension('ext.flutter.profileWidgetBuilds',
      isolateId: main.id, args: {'enabled': 'true'});
  await service.clearVMTimeline();
  final seen = <String>{};
  final events = <Map<String, dynamic>>[];
  Future<void> drain() async {
    final t = await service.getVMTimeline();
    for (final e in t.traceEvents!) {
      final j = e.json!;
      final key = '${j['name']}|${j['ph']}|${j['ts']}|${j['tid']}|${j['id']}';
      if (seen.add(key)) events.add(Map<String, dynamic>.from(j));
    }
  }
  stdout.writeln('RECORDING');
  while (!stop.existsSync()) {
    await Future<void>.delayed(const Duration(seconds: 1));
    await drain();
  }
  await drain();
  events.sort((a, b) => ((a['ts'] ?? 0) as int).compareTo((b['ts'] ?? 0) as int));
  File('$out.trace.json').writeAsStringSync(jsonEncode({'traceEvents': events}));
  File('$out.isolates.json').writeAsStringSync(jsonEncode(isolateStarts));
  stdout.writeln('SAVED ${events.length} events, ${isolateStarts.length} isolate starts');
  await service.dispose();
}
