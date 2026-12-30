import 'dart:convert';
import 'dart:io';
import 'package:flutter/services.dart';

import 'gateway.dart';

class LocalGateway implements Gateway {
  static const channel = MethodChannel('psyche/desktop');
  Process? process;
  bool stopping = false;

  @override
  Future<String?> pick() => channel.invokeMethod<String>('pick');

  @override
  Future<void> open(String path) async {
    if (await channel.invokeMethod<bool>('open', path) != true) {
      throw 'Impossible d’ouvrir ce fichier.';
    }
  }

  @override
  void cancel() {
    stopping = true;
    process?.kill();
  }

  @override
  Future<Data> run(String action, Data fields, Progress onStep) async {
    if (process != null) throw 'Une opération est déjà en cours.';
    stopping = false;
    final root = File(Platform.resolvedExecutable).parent.parent.path;
    final bundled = '$root/Resources/python/bin/python3';
    final python = File(bundled).existsSync()
        ? bundled
        : Platform.environment['AI_PSYCHE_PYTHON'];
    if (python == null || !File(python).existsSync())
      throw 'Python introuvable. Vérifie l’installation locale.';
    final task = await Process.start(
      python,
      ['-E', '-s', '-B', '-u', '-m', 'reports.desktop'],
      environment: {
        if (python == bundled)
          'AI_PSYCHE_LLAMA': '$root/Resources/llama/llama-completion',
        'PYTHONUTF8': '1',
      },
      workingDirectory: '$root/Resources/engine',
    );
    process = task;
    if (stopping) task.kill();
    try {
      final stderr = task.stderr.drain<void>();
      task.stdin.add(utf8.encode(jsonEncode({'action': action, ...fields})));
      await task.stdin.close();
      Data? result;
      String? issue;
      await for (final line
          in task.stdout
              .transform(utf8.decoder)
              .transform(const LineSplitter())) {
        final event = jsonDecode(line) as Data;
        if (event.containsKey('progress')) onStep(event);
        result = event['result'] as Data?;
        issue = event['error'] as String?;
      }
      final code = await task.exitCode;
      await stderr;
      if (stopping) throw 'Opération annulée.';
      if (issue != null) throw issue;
      if (code != 0 || result == null)
        throw 'Le moteur local n’a pas pu terminer. Vérifie les accès aux fichiers.';
      return result;
    } finally {
      process = null;
    }
  }
}
