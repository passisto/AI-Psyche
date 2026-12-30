import 'languages.dart';
import 'package:material_ui/material_ui.dart';
import 'bridge.dart';
import 'illustration.dart';

List<String> get titles => [
  tr('Accueil'),
  tr('Mes patients'),
  tr('Importation'),
  tr('Consultation'),
  tr('Bilan'),
  tr('Rapport détaillé'),
  tr('Suivi'),
  tr('Psychologue'),
  tr('Paramètres'),
];
const icons = [
  Icons.home_outlined,
  Icons.folder_open_rounded,
  Icons.file_upload_outlined,
  Icons.graphic_eq_rounded,
  Icons.article_outlined,
  Icons.menu_book_outlined,
  Icons.history,
  Icons.forum_outlined,
  Icons.tune_rounded,
];
TextStyle serif(double n, [Color color = ink]) => TextStyle(
  fontFamily: 'Georgia',
  fontFamilyFallback: const ['DejaVuSans'],
  fontSize: n,
  height: 1.16,
  color: color,
  letterSpacing: -.35,
);
Widget gap([double n = 16]) => SizedBox(height: n, width: n);
Widget note(String text, {Color color = muted, double size = 14}) => Text(
  text,
  style: TextStyle(color: color, fontSize: size, height: 1.5),
);
Widget badge(String text, {bool light = false}) => Text(
  text.toUpperCase(),
  style: TextStyle(
    fontSize: 11.5,
    color: light ? const Color(0xff9dc4b8) : primary,
    fontWeight: FontWeight.w700,
    letterSpacing: 1.35,
  ),
);
Widget box(Widget child, {Color color = Colors.white, double padding = 24}) =>
    Container(
      width: double.infinity,
      padding: EdgeInsets.all(padding),
      decoration: BoxDecoration(
        color: color,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: border),
      ),
      child: child,
    );
Widget button(
  String text,
  IconData icon,
  VoidCallback? onTap, {
  bool soft = false,
}) => FilledButton.icon(
  onPressed: onTap,
  style: FilledButton.styleFrom(
    backgroundColor: soft ? mint : ink,
    foregroundColor: soft ? ink : Colors.white,
    minimumSize: const Size(0, 44),
    padding: const EdgeInsets.symmetric(horizontal: 19, vertical: 13),
    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
  ),
  icon: Icon(icon, size: 19),
  label: Text(
    text,
    style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 14),
  ),
);
Widget stack(List<Widget> children) => Column(
  crossAxisAlignment: CrossAxisAlignment.start,
  mainAxisSize: MainAxisSize.min,
  children: children,
);
String modelName(String id) => id == '30b' ? 'Qwen3 · 30B' : 'Qwen3 · 14B';
String when(int value) {
  final d = DateTime.fromMillisecondsSinceEpoch(value * 1000);
  if (selectedLanguage.value != 'fr')
    return '${d.year}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';
  const names = [
    'janv.',
    'févr.',
    'mars',
    'avr.',
    'mai',
    'juin',
    'juil.',
    'août',
    'sept.',
    'oct.',
    'nov.',
    'déc.',
  ];
  return '${d.day} ${names[d.month - 1]} ${d.year}';
}

class Desk extends StatefulWidget {
  final Gateway? gateway;
  const Desk({super.key, this.gateway});
  @override
  State<Desk> createState() => _DeskState();
}

class _DeskState extends State<Desk> {
  late final Gateway api = widget.gateway ?? LocalGateway();
  final name = TextEditingController(text: 'ChatGPT');
  final question = TextEditingController();
  final scroll = ScrollController();
  Data patients = {},
      reports = {},
      models = {},
      preview = {},
      doc = {},
      progress = {};
  final List<Data> messages = [];
  int page = 0, chapter = 0, skipped = 0;
  bool busy = false;
  String operation = '',
      error = '',
      path = '',
      patient = '',
      model = '30b',
      ident = '',
      directory = '';
  List<String> get sorted => reports.keys.toList()
    ..sort((a, b) => (reports[b]['time'] as int).compareTo(reports[a]['time']));
  @override
  void initState() {
    super.initState();
    load();
  }

  @override
  void dispose() {
    api.cancel();
    name.dispose();
    question.dispose();
    scroll.dispose();
    super.dispose();
  }

  Future<void> guard(String what, Future<void> Function() task) async {
    if (busy) return;
    setState(() {
      busy = true;
      operation = what;
      error = '';
      progress = {};
    });
    try {
      await task();
    } catch (e) {
      if (mounted) {
        if (scroll.hasClients) scroll.jumpTo(0);
        setState(() {
          final message = e is String
              ? e
              : 'Le moteur local ne répond pas. Vérifie son installation.';
          error =
              selectedLanguage.value == 'fr' ||
                  translations.containsKey(message)
              ? tr(message)
              : tr('Opération impossible. Vérifie les fichiers locaux.');
        });
      }
    } finally {
      if (mounted)
        setState(() {
          busy = false;
          operation = '';
        });
    }
  }

  Future<Data> call(String action, [Data args = const {}]) =>
      api.run(action, args, (v) {
        if (mounted) setState(() => progress = v);
      });
  Future<void> refresh() async {
    final result = await call('list');
    if (!mounted) return;
    setState(() {
      patients = result['people'];
      reports = result['reports'];
      if (!reports.containsKey(ident)) {
        doc = {};
        ident = '';
        messages.clear();
        question.clear();
      }
      models = result['models'];
      directory = result['root'];
      skipped = result['skipped'];
      if (models[model] != true && models.containsValue(true))
        model = models.keys.firstWhere((m) => models[m] == true);
      if (!patients.containsKey(patient))
        patient = patients.isEmpty ? '' : patients.keys.last;
    });
  }

  Future<void> load() => guard(tr('Chargement'), refresh);
  void go(int n) {
    if (!mounted) return;
    setState(() {
      page = n;
      error = '';
      chapter = 0;
    });
    if (scroll.hasClients) scroll.jumpTo(0);
  }

  Future<void> readReport(String key, int target) async {
    final result = await call('open', {'id': key});
    if (!mounted) return;
    if (ident != key) {
      messages.clear();
      question.clear();
    }
    doc = result;
    ident = key;
    go(target);
  }

  void view(String key, [int target = 4]) =>
      guard(tr('Vérification des lettres'), () => readReport(key, target));
  void navigate(int n) {
    if ([4, 5, 7].contains(n) && doc.isEmpty && reports.isNotEmpty) {
      view(sorted.first, n);
      return;
    }
    go(n);
  }

  void local(String file) => guard(tr('Ouverture'), () => api.open(file));
  void pick() => guard(tr('Lecture de l’archive'), () async {
    final file = await api.pick();
    if (file == null) return;
    setState(() {
      preview = {};
      path = '';
    });
    final info = await call('preview', {'path': file});
    if (mounted)
      setState(() {
        path = file;
        preview = info;
      });
  });
  void confirm() => guard(tr('Import chiffré'), () async {
    final item = await call('import', {
      'name': name.text,
      'path': path,
      'archive': preview['archive'],
    });
    patient = item['id'];
    await refresh();
    path = '';
    preview = {};
    go(3);
  });
  void generate() => guard(tr('Rédaction locale'), () async {
    final item = await call('generate', {
      'id': patient,
      'model': model,
      'language': selectedLanguage.value,
    });
    await refresh();
    await readReport(item['id'], 4);
  });
  void ask() => guard(tr('Lecture du dossier'), () async {
    final q = question.text.trim();
    final a = await call('ask', {'id': ident, 'question': q});
    if (!mounted) return;
    setState(() {
      messages.insert(0, {'question': q, ...a});
      question.clear();
    });
  });
  Future<void> rename(String id) async {
    final field = TextEditingController(text: patients[id]['name']);
    final v = await showDialog<String>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(tr('Renommer le dossier')),
        content: TextField(autofocus: true, controller: field, maxLength: 60),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: Text(tr('Annuler')),
          ),
          button(
            tr('Enregistrer'),
            Icons.done,
            () => Navigator.pop(ctx, field.text),
          ),
        ],
      ),
    );
    if (v != null && mounted)
      guard(tr('Enregistrement'), () async {
        await call('rename', {'id': id, 'name': v});
        await refresh();
      });
  }

  @override
  Widget build(BuildContext context) {
    final wide = MediaQuery.sizeOf(context).width >= 1080;
    return Scaffold(
      body: Row(
        children: [
          Container(
            width: wide ? 218 : 184,
            color: ink,
            padding: EdgeInsets.symmetric(
              horizontal: wide ? 16 : 10,
              vertical: 20,
            ),
            child: Column(
              children: [
                Padding(
                  padding: const EdgeInsets.only(left: 9, bottom: 22, top: 4),
                  child: Row(
                    children: [
                      const CustomPaint(size: Size.square(38), painter: Mark()),
                      gap(10),
                      Text('AI Psyche', style: serif(24, Colors.white)),
                    ],
                  ),
                ),
                Expanded(
                  child: ListView(
                    children: [
                      for (int n = 0; n < 8; n++) ...[
                        if (n == 0 || n == 4)
                          Padding(
                            padding: EdgeInsets.fromLTRB(
                              13,
                              n == 0 ? 6 : 23,
                              0,
                              9,
                            ),
                            child: badge(
                              n == 0 ? tr('Espace privé') : tr('Mes résultats'),
                              light: true,
                            ),
                          ),
                        nav(n),
                      ],
                    ],
                  ),
                ),
                const Divider(color: Color(0x35ffffff)),
                nav(8),
                Padding(
                  padding: const EdgeInsets.only(left: 14, top: 11, bottom: 3),
                  child: Row(
                    children: [
                      const Icon(
                        Icons.circle,
                        size: 8,
                        color: Color(0xffabd8bb),
                      ),
                      gap(9),
                      note(
                        tr('Hors ligne'),
                        size: 13,
                        color: const Color(0xffd5e5dd),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          Expanded(
            child: Column(
              children: [
                Padding(
                  padding: EdgeInsets.fromLTRB(
                    wide ? 40 : 26,
                    26,
                    wide ? 40 : 26,
                    20,
                  ),
                  child: Row(
                    children: [
                      Expanded(child: Text(titles[page], style: serif(30))),
                      if (busy && operation != tr('Rédaction locale')) ...[
                        const SizedBox.square(
                          dimension: 14,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        ),
                        gap(9),
                        Flexible(child: note(operation)),
                        gap(),
                      ],
                      DropdownButton<String>(
                        key: const ValueKey('language'),
                        value: selectedLanguage.value,
                        underline: const SizedBox.shrink(),
                        icon: const Icon(Icons.language, size: 19),
                        items: [
                          for (final item in languages.entries)
                            DropdownMenuItem(
                              value: item.key,
                              child: Text(item.value),
                            ),
                        ],
                        onChanged: busy
                            ? null
                            : (code) {
                                if (code != null)
                                  setState(() {
                                    selectedLanguage.value = code;
                                    error = '';
                                  });
                              },
                      ),
                      gap(16),
                      if (wide)
                        Icon(
                          Icons.lock_outline_rounded,
                          color: primary,
                          size: 17,
                        ),
                      gap(7),
                      if (wide) note(tr('Sur cet appareil'), size: 13),
                    ],
                  ),
                ),
                const Divider(height: 1, color: border),
                Expanded(
                  child: SelectionArea(
                    child: ListView(
                      controller: scroll,
                      padding: EdgeInsets.symmetric(
                        horizontal: wide ? 40 : 26,
                        vertical: 26,
                      ),
                      children: [
                        if (error != '') ...[
                          box(
                            Row(
                              children: [
                                Expanded(child: note(error, color: clay)),
                                IconButton(
                                  onPressed: load,
                                  tooltip: tr('Actualiser'),
                                  icon: const Icon(Icons.refresh),
                                ),
                              ],
                            ),
                            color: const Color(0xffffefe2),
                            padding: 13,
                          ),
                          gap(),
                        ],
                        if (skipped > 0) ...[
                          note(
                            tr(
                              'Certains dossiers sont incomplets et ne peuvent pas être ouverts.',
                            ),
                            color: clay,
                          ),
                          gap(),
                        ],
                        content(),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget nav(int n) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 2),
    child: Material(
      color: page == n ? const Color(0xff336054) : Colors.transparent,
      borderRadius: BorderRadius.circular(11),
      child: InkWell(
        onTap: busy ? null : () => navigate(n),
        borderRadius: BorderRadius.circular(11),
        child: Padding(
          padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 13),
          child: Row(
            children: [
              Icon(
                icons[n],
                size: 21,
                color: page == n
                    ? const Color(0xffffd6a5)
                    : const Color(0xffb7d0c7),
              ),
              gap(12),
              Expanded(
                child: Text(
                  titles[n],
                  style: TextStyle(
                    fontSize: 14,
                    fontWeight: page == n ? FontWeight.w600 : FontWeight.w400,
                    color: page == n ? Colors.white : const Color(0xffe3ede8),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    ),
  );
  Widget content() => switch (page) {
    0 => home(),
    1 => folders(),
    2 => importer(),
    3 => session(),
    4 => reader(false),
    5 => reader(true),
    6 => history(),
    7 => dialogue(),
    _ => settings(),
  };
  Widget titleRow(String title, String action, VoidCallback tap) => Row(
    children: [
      Expanded(child: Text(title, style: serif(23))),
      TextButton(onPressed: busy ? null : tap, child: Text(action)),
    ],
  );
  Widget home() => stack([
    LayoutBuilder(
      builder: (context, bounds) {
        final small = bounds.maxWidth < 780;
        return ClipRRect(
          borderRadius: BorderRadius.circular(23),
          child: Container(
            height: small ? 324 : 330,
            color: const Color(0xffe8efe2),
            child: Stack(
              children: [
                Positioned(
                  top: 0,
                  bottom: 0,
                  right: 0,
                  width: bounds.maxWidth * .49,
                  child: const RepaintBoundary(
                    child: CustomPaint(painter: Portrait()),
                  ),
                ),
                Positioned(
                  left: small ? 23 : 34,
                  width: bounds.maxWidth * .54,
                  top: 0,
                  bottom: 0,
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      badge(tr('Consultation privée')),
                      gap(13),
                      Text(
                        tr('Et si ton IA prenait\nla parole ?'),
                        style: serif(small ? 31 : 39),
                      ),
                      gap(12),
                      note(
                        tr(
                          'Découvre ce que vos échanges racontent\nde votre façon de travailler ensemble.',
                        ),
                        size: small ? 13 : 15,
                      ),
                      gap(20),
                      button(
                        tr('Importer un historique'),
                        Icons.add_rounded,
                        busy ? null : () => go(2),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        );
      },
    ),
    gap(24),
    titleRow(tr('Dernières consultations'), tr('Tout voir'), () => go(6)),
    gap(9),
    if (reports.isEmpty)
      box(
        note(
          tr(
            'Après ton premier import, tes lettres resteront disponibles ici.',
          ),
        ),
      ),
    for (final key in sorted.take(3)) ...[entry(key), gap(11)],
    gap(6),
    Row(
      children: [
        const Icon(Icons.memory_outlined, size: 19, color: muted),
        gap(8),
        Expanded(
          child: note(
            models.containsValue(true)
                ? '${tr('Modèles disponibles')}   ·   ${models.keys.where((k) => models[k] == true).map(modelName).join('     /     ')}'
                : tr('Aucun modèle local détecté'),
            size: 13,
          ),
        ),
        TextButton(
          onPressed: busy ? null : () => go(8),
          child: Text(tr('Réglages')),
        ),
      ],
    ),
  ]);
  Widget entry(String k) {
    final r = reports[k];
    final names = patients.values
        .where((p) => p['archive'] == r['archive'])
        .map((p) => p['name']);
    final subject = names.length == 1 ? names.first : 'ChatGPT';
    return Material(
      color: Colors.white,
      shape: RoundedRectangleBorder(
        side: const BorderSide(color: border),
        borderRadius: BorderRadius.circular(16),
      ),
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: busy ? null : () => view(k),
        child: Padding(
          padding: const EdgeInsets.all(15),
          child: Row(
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(9),
                child: CustomPaint(
                  size: const Size(58, 70),
                  painter: Cover(r['model'] == '14b'),
                ),
              ),
              gap(17),
              Expanded(
                child: stack([
                  Text(
                    r['title'],
                    style: serif(21),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                  gap(6),
                  Text(
                    '$subject   ·   ${modelName(r['model'])}   ·   ${r['pages']} ${tr('pages')}',
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(color: muted, fontSize: 13),
                  ),
                ]),
              ),
              gap(8),
              note(when(r['time']), size: 13),
              gap(16),
              const Icon(Icons.arrow_forward_rounded, color: primary, size: 21),
              gap(5),
            ],
          ),
        ),
      ),
    );
  }

  Widget invite() => box(
    stack([
      Text(tr('Commence par un historique'), style: serif(23)),
      gap(),
      note(
        tr(
          'Sélectionne un export ChatGPT pour créer un dossier et recevoir tes deux lettres.',
        ),
      ),
      gap(),
      button(
        tr('Choisir un fichier'),
        Icons.upload_file,
        busy ? null : () => go(2),
      ),
    ]),
  );
  Widget folders() => stack([
    titleRow(tr('Dossiers importés'), tr('+  Nouveau patient'), () => go(2)),
    gap(),
    if (patients.isEmpty) invite(),
    for (final id in patients.keys) ...[
      box(
        Row(
          children: [
            const Icon(Icons.folder_open_outlined, color: primary, size: 30),
            gap(),
            Expanded(
              child: stack([
                Text(patients[id]['name'], style: serif(21)),
                note(
                  '${patients[id]['counts']['conversations']} ${tr('Conversations')}   ·   ${patients[id]['counts']['paires']} ${tr('Échanges')}',
                ),
              ]),
            ),
            IconButton(
              onPressed: busy ? null : () => rename(id),
              tooltip: tr('Renommer'),
              icon: const Icon(Icons.edit_outlined),
            ),
            gap(),
            button(
              tr('Consulter'),
              Icons.arrow_forward,
              busy
                  ? null
                  : () {
                      patient = id;
                      go(3);
                    },
            ),
          ],
        ),
      ),
      gap(),
    ],
    if (reports.isNotEmpty) ...[
      gap(),
      Text(tr('Lettres disponibles'), style: serif(23)),
      gap(),
      for (final id in sorted) ...[entry(id), gap(10)],
    ],
  ]);
  Widget stats(Data counts) => Wrap(
    spacing: 31,
    runSpacing: 16,
    children: [
      for (final e in {
        'conversations': tr('Conversations'),
        'paires': tr('Échanges'),
        'admissibles': tr('Paires admissibles'),
      }.entries)
        stack([
          Text('${counts[e.key] ?? '—'}', style: serif(27)),
          note(e.value, size: 13),
        ]),
    ],
  );
  Widget importer() => stack([
    box(
      stack([
        badge(tr('01   /   Export ChatGPT')),
        gap(14),
        Text(
          preview.isEmpty ? tr('Choisis ton historique') : preview['file'],
          style: serif(25),
        ),
        gap(9),
        note(
          tr(
            'Sélectionne l’archive ZIP ou le fichier JSON de conversations. L’aperçu ne crée aucun dossier.',
          ),
        ),
        gap(20),
        button(
          preview.isEmpty ? tr('Choisir un fichier') : tr('Changer de fichier'),
          Icons.folder_open,
          busy ? null : pick,
          soft: preview.isNotEmpty,
        ),
      ]),
    ),
    gap(),
    if (preview.isNotEmpty)
      box(
        stack([
          badge(tr('02   /   Aperçu')),
          gap(),
          stats(preview['counts']),
          gap(23),
          TextField(
            controller: name,
            maxLength: 60,
            enabled: !busy,
            decoration: InputDecoration(
              labelText: tr('Nom du dossier patient'),
              border: OutlineInputBorder(),
            ),
          ),
          gap(8),
          note(
            tr(
              'Le dossier est importé dans une base chiffrée. Conserve le fichier d’origine à son emplacement pour les prochaines générations.',
            ),
          ),
          gap(),
          button(
            tr('Confirmer l’import'),
            Icons.check_rounded,
            busy ? null : confirm,
          ),
        ]),
      ),
  ]);
  Widget chooseModel() => Wrap(
    spacing: 12,
    runSpacing: 8,
    children: [
      for (final id in ['30b', '14b'])
        ChoiceChip(
          label: Text(
            modelName(id) + (models[id] == true ? '' : tr(' indisponible')),
          ),
          selected: model == id,
          onSelected: busy || models[id] != true
              ? null
              : (_) => setState(() => model = id),
        ),
    ],
  );
  Widget modelSetup() => stack([
    note(
      tr(
        'Copie un des fichiers GGUF suivants dans le sous-dossier runtime du dossier de données.',
      ),
    ),
    gap(8),
    note(
      'Qwen3-14B-Q4_K_M.gguf\nQwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf',
      size: 13,
    ),
    gap(12),
    Wrap(
      spacing: 12,
      runSpacing: 8,
      children: [
        button(
          tr('Dossier de données'),
          Icons.folder_open_outlined,
          busy || directory.isEmpty ? null : () => local(directory),
          soft: true,
        ),
        button(tr('Actualiser'), Icons.refresh, busy ? null : load, soft: true),
      ],
    ),
    gap(),
  ]);
  Widget session() {
    if (patients.isEmpty) return invite();
    final code = selectedLanguage.value;
    final current =
        'consultation-$patient-$model${code == 'fr' ? '' : '-$code'}-verdict1-courrier1-r${code == 'fr' ? 6 : 5}-42';
    final saved =
        code == 'fr' && !reports.containsKey(current) && models[model] != true
        ? 'consultation-$patient-$model'
        : current;
    final previous = sorted
        .where((k) => reports[k]['archive'] == patients[patient]['archive'])
        .toList();
    return stack([
      box(
        stack([
          badge(tr('Dossier patient')),
          gap(),
          DropdownButtonFormField<String>(
            initialValue: patient,
            isExpanded: true,
            decoration: const InputDecoration(border: OutlineInputBorder()),
            items: [
              for (final k in patients.keys)
                DropdownMenuItem(value: k, child: Text(patients[k]['name'])),
            ],
            onChanged: busy
                ? null
                : (value) => setState(() => patient = value!),
          ),
          gap(),
          stats(patients[patient]['counts']),
          gap(24),
          badge(tr('Modèle de rédaction')),
          gap(10),
          chooseModel(),
          gap(),
          if (!models.containsValue(true)) modelSetup(),
          note(
            tr(
              'Ton IA t’écrit une lettre courte et une lettre plus détaillée, inspirées de tes échanges. Ses émotions et son avenir relèvent de la fiction. La rédaction peut prendre plusieurs minutes.',
            ),
          ),
          gap(),
          if (busy && operation == tr('Rédaction locale')) ...[
            LinearProgressIndicator(
              value: progress.isEmpty
                  ? null
                  : (progress['index'] as int) / (progress['total'] as int),
            ),
            gap(),
            Row(
              children: [
                Expanded(
                  child: note(
                    tr(progress['progress'] ?? 'Préparation du dossier…'),
                  ),
                ),
                TextButton(onPressed: api.cancel, child: Text(tr('Annuler'))),
              ],
            ),
          ] else if (reports.containsKey(saved))
            button(
              tr('Rouvrir la consultation'),
              Icons.menu_book_outlined,
              busy ? null : () => view(saved),
            )
          else
            button(
              tr('Lancer la consultation'),
              Icons.auto_awesome_outlined,
              busy || models[model] != true ? null : generate,
            ),
        ]),
      ),
      if (previous.isNotEmpty) ...[
        gap(24),
        Text(tr('Déjà rédigé pour cet historique'), style: serif(23)),
        gap(),
        for (final k in previous) ...[entry(k), gap(10)],
      ],
    ]);
  }

  Widget proof(String sid, {bool expanded = false}) {
    final item = doc['sources'][sid];
    return Container(
      margin: const EdgeInsets.only(top: 10),
      decoration: BoxDecoration(
        color: mint,
        borderRadius: BorderRadius.circular(12),
      ),
      child: ExpansionTile(
        key: ValueKey('$ident-$page-$chapter-$sid'),
        tilePadding: const EdgeInsets.symmetric(horizontal: 14),
        shape: const Border(),
        initiallyExpanded: expanded,
        leading: const Icon(
          Icons.chat_bubble_outline_rounded,
          color: primary,
          size: 18,
        ),
        title: Text(
          '${tr('Échange')} $sid',
          style: const TextStyle(
            color: primary,
            fontSize: 14,
            fontWeight: FontWeight.w600,
          ),
        ),
        expandedCrossAxisAlignment: CrossAxisAlignment.start,
        childrenPadding: const EdgeInsets.fromLTRB(17, 0, 17, 18),
        children: [
          for (final k in ['propriétaire', 'IA']) ...[
            gap(5),
            badge(k == 'IA' ? tr('Moi') : tr('Toi')),
            gap(4),
            note(item[k], color: ink, size: 15),
            gap(8),
          ],
          if (item['partiel'].contains(true))
            note(tr('Extrait partiel du message.'), size: 12),
        ],
      ),
    );
  }

  Widget chapterBody(Data row, int idx, {bool detailed = false}) {
    final key = (doc[detailed ? 'detail' : 'synthese'] as Data).keys.elementAt(
      idx,
    );
    final period = const {
      'semaine': 'J + 7',
      'mois': 'J + 30',
      'trimestre': 'J + 90',
    }[key];
    return stack([
      badge(period ?? '${tr('Chapitre')} ${idx + 1}'),
      gap(8),
      Text(row['titre'], style: serif(25)),
      gap(13),
      for (final k in row.keys.where((s) => s.startsWith('paragraphe'))) ...[
        Text(
          row[k],
          style: const TextStyle(
            fontFamily: 'Georgia',
            fontFamilyFallback: const ['DejaVuSans'],
            height: 1.65,
            fontSize: 17,
            color: ink,
          ),
        ),
        gap(12),
      ],
      for (final id in row['sources'])
        proof(id, expanded: detailed && ['premier', 'second'].contains(key)),
    ]);
  }

  Widget switcher() => DropdownButton<String>(
    value: ident,
    isExpanded: true,
    underline: const SizedBox(),
    items: [
      for (final k in sorted)
        DropdownMenuItem(
          value: k,
          child: Text(
            '${reports[k]['title']}   ·   ${modelName(reports[k]['model'])}',
            overflow: TextOverflow.ellipsis,
            style: serif(20),
          ),
        ),
    ],
    onChanged: busy ? null : (k) => view(k!, page),
  );
  Widget reader(bool full) {
    if (doc.isEmpty) return invite();
    final kind = full ? 'detail' : 'synthese';
    final rows = (doc[kind] as Data).values.toList();
    return stack([
      Row(
        children: [
          Expanded(child: switcher()),
          gap(),
          button(
            tr('Ouvrir le PDF'),
            Icons.picture_as_pdf_outlined,
            busy ? null : () => local('${doc['pdf']}/$kind.pdf'),
          ),
        ],
      ),
      gap(12),
      if (doc['format'] == 'courrier1') ...[
        Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 720),
            child: box(
              stack([
                for (final entry in (doc[kind] as Data).entries) ...[
                  Directionality(
                    textDirection: doc['language'] == 'ar'
                        ? TextDirection.rtl
                        : TextDirection.ltr,
                    child: Align(
                      alignment: entry.key == 'signature'
                          ? AlignmentDirectional.centerEnd
                          : AlignmentDirectional.centerStart,
                      child: SelectableText(
                        entry.value as String,
                        style: serif(
                          entry.key.startsWith('paragraphe') ? 18 : 21,
                        ).copyWith(height: 1.65),
                      ),
                    ),
                  ),
                  gap(14),
                ],
              ]),
              padding: 32,
            ),
          ),
        ),
        gap(),
        button(
          full ? tr('Lire la lettre courte') : tr('Lire la lettre détaillée'),
          Icons.menu_book_outlined,
          busy ? null : () => go(full ? 4 : 5),
          soft: true,
        ),
      ] else ...[
        note(doc['headings']['cadre']),
        gap(),
      ],
      if (doc['format'] != 'courrier1' && !full) ...[
        box(
          stack([
            stats(doc['counts']),
            gap(12),
            note(
              tr(
                'Les lettres explorent une sélection d’échanges. Aucun score relationnel n’est calculé dans ce mode.',
              ),
              size: 13,
            ),
          ]),
          color: mint,
        ),
        gap(),
        button(
          tr('Lire le rapport détaillé'),
          Icons.menu_book_outlined,
          busy ? null : () => go(5),
          soft: true,
        ),
        gap(),
        for (int i = 0; i < rows.length; i++) ...[
          box(
            chapterBody(rows[i], i),
            color: i == 2 ? const Color(0xfffcf0df) : Colors.white,
          ),
          gap(),
        ],
        button(
          tr('Explorer les 15 chapitres'),
          Icons.arrow_forward,
          busy ? null : () => go(5),
        ),
      ] else if (doc['format'] != 'courrier1') ...[
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SizedBox(
              width: MediaQuery.sizeOf(context).width < 1100 ? 182 : 230,
              child: stack([
                for (int i = 0; i < rows.length; i++)
                  Material(
                    color: i == chapter ? mint : Colors.transparent,
                    borderRadius: BorderRadius.circular(10),
                    child: ListTile(
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(10),
                      ),
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 11,
                      ),
                      dense: true,
                      title: Text(
                        '${(i + 1).toString().padLeft(2, '0')}    ${rows[i]['titre']}',
                        style: TextStyle(
                          fontSize: 13,
                          color: ink,
                          fontWeight: chapter == i
                              ? FontWeight.w700
                              : FontWeight.w400,
                        ),
                      ),
                      onTap: () => selectChapter(i),
                    ),
                  ),
              ]),
            ),
            gap(),
            Expanded(
              child: box(
                stack([
                  chapterBody(rows[chapter], chapter, detailed: true),
                  gap(22),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      IconButton(
                        tooltip: tr('Chapitre précédent'),
                        onPressed: chapter == 0
                            ? null
                            : () => selectChapter(chapter - 1),
                        icon: const Icon(Icons.arrow_back),
                      ),
                      note(
                        '${chapter + 1} ${selectedLanguage.value == 'fr' ? 'sur' : '/'} ${rows.length}',
                      ),
                      IconButton(
                        tooltip: tr('Chapitre suivant'),
                        onPressed: chapter + 1 == rows.length
                            ? null
                            : () => selectChapter(chapter + 1),
                        icon: const Icon(Icons.arrow_forward),
                      ),
                    ],
                  ),
                ]),
              ),
            ),
          ],
        ),
      ],
    ]);
  }

  void selectChapter(int n) {
    setState(() => chapter = n);
    if (scroll.hasClients) scroll.jumpTo(0);
  }

  Widget history() => stack([
    Text(tr('Tes consultations'), style: serif(24)),
    gap(8),
    note(
      tr(
        'Retrouve tes lectures par date et par modèle. Deux modèles peuvent interpréter différemment les mêmes échanges.',
      ),
    ),
    gap(22),
    if (reports.isEmpty) invite(),
    for (final id in sorted) ...[entry(id), gap(12)],
  ]);
  Widget dialogue() {
    if (doc.isEmpty) return invite();
    return stack([
      switcher(),
      gap(),
      box(
        stack([
          badge(tr('Dialogue privé')),
          gap(11),
          Text(tr('Une question sur tes échanges ?'), style: serif(23)),
          gap(7),
          note(
            tr(
              'Le modèle local relit la synthèse et les extraits retenus. Tu peux vérifier sa réponse avec les messages sources. Les questions restent dans cette fenêtre.',
            ),
          ),
          gap(),
          TextField(
            controller: question,
            minLines: 2,
            maxLines: 5,
            maxLength: 800,
            enabled: !busy,
            decoration: InputDecoration(
              hintText: tr(
                'Quelles erreurs pourraient venir de l’assistante ?',
              ),
              border: OutlineInputBorder(),
            ),
          ),
          gap(10),
          if (busy && operation == tr('Lecture du dossier'))
            button(tr('Annuler'), Icons.close, api.cancel, soft: true)
          else
            button(
              tr('Poser ma question'),
              Icons.arrow_upward,
              busy ? null : ask,
            ),
        ]),
      ),
      for (final item in messages) ...[
        gap(),
        box(
          stack([
            Text(item['question'], style: serif(20)),
            gap(),
            note(item['réponse'], size: 16, color: ink),
            for (final sid in item['sources']) proof(sid),
          ]),
        ),
      ],
    ]);
  }

  Widget settings() => stack([
    box(
      stack([
        badge(tr('Rédaction sur cet appareil')),
        gap(14),
        chooseModel(),
        gap(8),
        modelSetup(),
        note(
          tr(
            'Ce choix s’applique à la prochaine consultation de cette session. L’ouverture des PDF ne nécessite pas de modèle.',
          ),
        ),
        gap(),
        note(
          tr('Langue des prochaines lettres') +
              '    ·    ' +
              languages[selectedLanguage.value]!,
        ),
        gap(5),
        note(tr('Connexion    ·    Hors ligne, sans télémétrie')),
      ]),
    ),
    gap(),
    box(
      stack([
        badge(tr('Données locales')),
        gap(12),
        note(
          tr(
            'Les imports sont chiffrés avec SQLCipher. La clé locale, les traces de rédaction et les rapports restent lisibles par ton compte utilisateur. Le dossier contient des données privées.',
          ),
        ),
        gap(14),
        button(
          tr('Ouvrir le dossier de données'),
          Icons.folder_open_outlined,
          busy || directory.isEmpty ? null : () => local(directory),
          soft: true,
        ),
      ]),
    ),
    gap(18),
    note('AI Psyche   ·   0.8.0-beta.2', size: 13),
  ]);
}
