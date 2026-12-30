import 'dart:convert';
import 'dart:js_interop';
import 'gateway.dart';

@JS('psyche.pick')
external JSPromise<JSString?> _pick();
@JS('psyche.open')
external JSPromise<JSBoolean> _open(JSString path);
@JS('psyche.run')
external JSPromise<JSString> _run(JSString request, JSFunction callback);
@JS('psyche.cancel')
external void _stop();

class LocalGateway implements Gateway {
  @override
  Future<String?> pick() async => (await _pick().toDart)?.toDart;
  @override
  Future<void> open(String path) async {
    if (!(await _open(path.toJS).toDart).toDart) {
      throw 'Impossible d’ouvrir ce fichier.';
    }
  }

  @override
  void cancel() => _stop();
  @override
  Future<Data> run(String action, Data fields, Progress onStep) async {
    void progress(JSString message) =>
        onStep(jsonDecode(message.toDart) as Data);
    final request = jsonEncode({'action': action, ...fields});
    final response =
        jsonDecode((await _run(request.toJS, progress.toJS).toDart).toDart)
            as Data;
    if (response['error'] != null) throw response['error'] as String;
    return response['result'] as Data;
  }
}
