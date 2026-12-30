typedef Data = Map<String, dynamic>;
typedef Progress = void Function(Data);

abstract class Gateway {
  Future<String?> pick();
  Future<void> open(String path);
  Future<Data> run(String action, Data fields, Progress onStep);
  void cancel();
}
