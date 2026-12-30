import 'languages.dart';
import 'package:material_ui/material_ui.dart';
import 'desk.dart';

void main() => runApp(const PsycheApp());

class PsycheApp extends StatelessWidget {
  const PsycheApp({super.key});
  @override
  Widget build(BuildContext context) => ValueListenableBuilder<String>(
    valueListenable: selectedLanguage,
    builder: (context, code, child) => MaterialApp(
      title: 'AI Psyche',
      debugShowCheckedModeBanner: false,
      locale: Locale(code),
      localizationsDelegates: GlobalMaterialLocalizations.delegates,
      supportedLocales: [for (final key in languages.keys) Locale(key)],
      theme: ThemeData(fontFamilyFallback: const ['DejaVuSans'],
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xff186457)),
        scaffoldBackgroundColor: const Color(0xfffafaf7),
        useMaterial3: true,
      ),
      home: const Desk(),
    ),
  );
}
