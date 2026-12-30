import 'package:ai_psyche/languages.dart';
import 'dart:async';
import 'dart:io';
import 'package:ai_psyche/bridge.dart';
import 'package:ai_psyche/desk.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

class Atelier implements Gateway {
  final opened = <String>[];
  static const info = {
    'name': 'Atelier',
    'archive': 'a',
    'file': 'atelier.zip',
    'counts': {'conversations': 2, 'paires': 34, 'admissibles': 16},
  };
  final people = <String, dynamic>{};
  final reports = <String, dynamic>{};
  Completer<Data>? waiting;
  String? language;
  bool fail = false;
  bool available = true;
  @override
  Future<String?> pick() async => '/atelier.zip';
  @override
  Future<void> open(String path) async {
    opened.add(path);
  }

  @override
  void cancel() {
    waiting?.completeError('Opération annulée.');
    waiting = null;
  }

  Data chapters(int count) => {
    for (var i = 0; i < count; i++)
      'c$i': {
        'titre': 'Carnet de dessins $i',
        'paragraphe1': 'Je te propose de relire ce passage.',
        'sources': ['A1'],
      },
  };
  @override
  Future<Data> run(String action, Data fields, Progress onStep) async {
    switch (action) {
      case 'list':
        return {
          'people': people,
          'reports': reports,
          'models': {'30b': available, '14b': available},
          'root': '/atelier',
          'skipped': 0,
        };
      case 'preview':
        return info;
      case 'import':
        if (fail) throw 'Le fichier a changé.';
        expect(fields['archive'], 'a');
        people['p'] = info;
        return {'id': 'p'};
      case 'generate':
        language = fields['language'];
        onStep({
          'progress': 'Rédaction de la confession',
          'index': 2,
          'total': 11,
        });
        if (waiting != null) return waiting!.future;
        reports['r'] = {
          'model': fields['model'],
          'time': 12345,
          'title': 'Un carnet',
          'archive': 'a',
          'pages': 10,
        };
        return {'id': 'r'};
      case 'open':
        return {
          'headings': {'cadre': 'Fiction'},
          'pdf': '/lettres',
          'sources': {
            'A1': {
              'propriétaire': 'Quel crayon ?',
              'IA': 'Le bleu.',
              'partiel': [false, false],
            },
          },
          'counts': info['counts'],
          'detail': chapters(15),
          'synthese': chapters(7),
        };
      case 'ask':
        return {
          'réponse': 'Je peux me tromper.',
          'sources': ['A1'],
        };
      default:
        throw StateError(action);
    }
  }
}

Future<void> start(WidgetTester t, Atelier a, Size size) async {
  t.view.devicePixelRatio = 1;
  t.view.physicalSize = size;
  addTearDown(t.view.resetPhysicalSize);
  addTearDown(t.view.resetDevicePixelRatio);
  await t.pumpWidget(
    MaterialApp(
      locale: const Locale('fr'),
      supportedLocales: const [Locale('fr')],
      localizationsDelegates: GlobalMaterialLocalizations.delegates,
      home: Desk(gateway: a),
    ),
  );
  await t.pumpAndSettle();
}

Future<void> tap(WidgetTester t, String name) async {
  final target = find.text(name).first;
  await t.ensureVisible(target);
  await t.pumpAndSettle();
  await t.tap(target);
  await t.pumpAndSettle();
}

void main() {
  setUpAll(() async {
    // Mesurer le texte avec les polices Mac plutôt que les carrés de test Ahem.
    for (final family in [
      'Georgia',
      'Roboto',
      '.SF UI Text',
      '.SF Pro Text',
      '.SF Pro Display',
    ]) {
      final file = File(
        '/System/Library/Fonts/Supplemental/${family == 'Georgia' ? 'Georgia' : 'Arial'}.ttf',
      );
      if (file.existsSync()) {
        await (FontLoader(family)..addFont(
              Future.value(ByteData.sublistView(file.readAsBytesSync())),
            ))
            .load();
      }
    }
  });
  testWidgets('Sept langues et passage à la lecture arabe', (t) async {
    addTearDown(() => selectedLanguage.value = 'fr');
    for (final row in translations.values) {
      expect(row.length, languages.length - 1);
      expect(row.every((s) => s.isNotEmpty), isTrue);
    }
    final a = Atelier();
    t.view.devicePixelRatio = 1;
    t.view.physicalSize = const Size(870, 580);
    addTearDown(t.view.resetPhysicalSize);
    addTearDown(t.view.resetDevicePixelRatio);
    await t.pumpWidget(
      ValueListenableBuilder<String>(
        valueListenable: selectedLanguage,
        builder: (context, code, child) => MaterialApp(
          locale: Locale(code),
          supportedLocales: [for (final k in languages.keys) Locale(k)],
          localizationsDelegates: GlobalMaterialLocalizations.delegates,
          home: Desk(gateway: a),
        ),
      ),
    );
    await t.pumpAndSettle();
    for (final item in languages.entries.skip(1)) {
      await t.tap(find.byKey(const ValueKey('language')));
      await t.pumpAndSettle();
      await t.tap(find.text(item.value).last);
      await t.pumpAndSettle();
      expect(selectedLanguage.value, item.key);
      expect(find.text(tr('Importer un historique')), findsOneWidget);
      expect(
        Directionality.of(t.element(find.byType(Desk))),
        item.key == 'ar' ? TextDirection.rtl : TextDirection.ltr,
      );
      expect(t.takeException(), isNull);
    }
    await tap(t, tr('Importer un historique'));
    await tap(t, tr('Choisir un fichier'));
    await tap(t, tr('Confirmer l’import'));
    await tap(t, tr('Lancer la consultation'));
    expect(a.language, 'ar');
  });
  testWidgets(
    'Importer, lire les deux lettres, retrouver une preuve et poser une question',
    (t) async {
      final a = Atelier();
      await start(t, a, const Size(1220, 810));
      await tap(t, 'Importer un historique');
      await tap(t, 'Choisir un fichier');
      expect(a.people, isEmpty);
      await tap(t, 'Confirmer l’import');
      await tap(t, 'Qwen3 · 14B');
      await tap(t, 'Lancer la consultation');
      expect(a.reports['r']['model'], '14b');
      await tap(t, 'Ouvrir le PDF');
      await tap(t, 'Lire le rapport détaillé');
      await tap(t, 'Ouvrir le PDF');
      expect(a.opened, ['/lettres/synthese.pdf', '/lettres/detail.pdf']);
      await tap(t, 'Échange A1');
      expect(find.text('Le bleu.'), findsOneWidget);
      await tap(t, '02    Carnet de dessins 1');
      expect(find.text('2 sur 15'), findsOneWidget);
      await tap(t, 'Psychologue');
      await t.enterText(find.byType(TextField), 'Une erreur ?');
      await tap(t, 'Poser ma question');
      expect(find.text('Je peux me tromper.'), findsOneWidget);
      for (final label in [
        'Suivi',
        'Mes patients',
        'Paramètres',
        'Accueil',
        'Bilan',
      ]) {
        await tap(t, label);
      }
      expect(find.text('Fiction'), findsOneWidget);
    },
  );
  testWidgets('Relire une consultation sans modèle disponible', (t) async {
    final a = Atelier()..available = false;
    a.people['p'] = Atelier.info;
    a.reports['consultation-p-30b'] = {
      'model': '30b',
      'time': 12345,
      'title': 'Un carnet',
      'archive': 'a',
      'pages': 10,
    };
    await start(t, a, const Size(1220, 810));
    await tap(t, 'Consultation');
    await tap(t, 'Rouvrir la consultation');
    expect(find.text('Fiction'), findsOneWidget);
    expect(a.reports.length, 1);
  });
  testWidgets(
    'Fenêtre minimale, erreur à l’import et annulation de la rédaction',
    (t) async {
      final a = Atelier()..fail = true;
      await start(t, a, const Size(870, 580));
      await tap(t, 'Importer un historique');
      await tap(t, 'Choisir un fichier');
      await tap(t, 'Confirmer l’import');
      expect(find.text('Le fichier a changé.'), findsOneWidget);
      a.fail = false;
      await tap(t, 'Confirmer l’import');
      a.waiting = Completer<Data>();
      await tap(t, 'Lancer la consultation');
      expect(find.text('Rédaction de la confession'), findsOneWidget);
      await tap(t, 'Annuler');
      expect(find.text('Opération annulée.'), findsOneWidget);
      await tap(t, 'Lancer la consultation');
      await tap(t, 'Lire le rapport détaillé');
      expect(find.text('1 sur 15'), findsOneWidget);
    },
  );
}
