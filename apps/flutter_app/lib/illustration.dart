import 'dart:math' as math;
import 'package:material_ui/material_ui.dart';

const ink = Color(0xff183c36);
const primary = Color(0xff196456);
const muted = Color(0xff586e67);
const border = Color(0xffdce4dd);
const clay = Color(0xffae553a);
const mint = Color(0xffe6f1e9);
const cream = Color(0xfffafaf7);

class Mark extends CustomPainter {
  const Mark();
  @override
  void paint(Canvas c, Size size) {
    final p = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.6
      ..color = const Color(0xffefcb9e);
    c.translate(size.width * .5, size.height * .5);
    for (int i = 0; i < 8; i++) {
      c.drawOval(
        Rect.fromCenter(
          center: Offset(0, -size.height * .16),
          width: size.width * .31,
          height: size.height * .62,
        ),
        p,
      );
      c.rotate(math.pi / 4);
    }
    c.drawCircle(Offset.zero, size.width * .09, p..style = PaintingStyle.fill);
  }

  @override
  bool shouldRepaint(Mark oldDelegate) => false;
}

// Gravure en couches, dessinée à la taille de la fenêtre.
class Portrait extends CustomPainter {
  const Portrait();
  @override
  void paint(Canvas c, Size s) {
    c.save();
    c.scale(s.width / 450, s.height / 300);
    final brush = Paint();
    void fill(Path path, int color) {
      c.drawPath(
        path,
        brush
          ..color = Color(color)
          ..style = PaintingStyle.fill,
      );
    }

    void line(Path path, int color, double width) {
      c.drawPath(
        path,
        brush
          ..color = Color(color)
          ..style = PaintingStyle.stroke
          ..strokeWidth = width
          ..strokeCap = StrokeCap.round,
      );
    }

    void star(double x, double y, double n, int color) {
      final path = Path()..moveTo(x, y - n);
      for (var i = 0; i < 4; i++) {
        final a = math.pi * i / 2;
        path.quadraticBezierTo(x, y, x + n * math.cos(a), y + n * math.sin(a));
      }
      fill(path, color);
    }

    final disk = Rect.fromCircle(center: const Offset(255, 154), radius: 134);
    c.drawOval(
      disk,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0xfff4bf83), Color(0xfff5e2c6)],
        ).createShader(disk),
    );
    for (var r = 144; r < 184; r += 11) {
      c.drawArc(
        Rect.fromCircle(center: const Offset(255, 154), radius: r.toDouble()),
        -math.pi * .97,
        math.pi * .98,
        false,
        Paint()
          ..color = const Color(0x447f9274)
          ..style = PaintingStyle.stroke
          ..strokeWidth = .7,
      );
    }
    fill(
      Path()
        ..moveTo(0, 300)
        ..cubicTo(95, 245, 80, 209, 198, 219)
        ..cubicTo(290, 235, 358, 141, 450, 154)
        ..lineTo(450, 300)
        ..close(),
      0xffb3c9b0,
    );
    fill(
      Path()
        ..moveTo(48, 300)
        ..cubicTo(150, 207, 298, 263, 450, 165)
        ..lineTo(450, 300)
        ..close(),
      0xff769e88,
    );
    final head = Path()
      ..moveTo(35, 301)
      ..cubicTo(64, 268, 129, 266, 131, 222)
      ..cubicTo(132, 201, 97, 177, 106, 124)
      ..cubicTo(116, 51, 195, 43, 222, 102)
      ..cubicTo(228, 117, 220, 128, 226, 139)
      ..lineTo(239, 159)
      ..quadraticBezierTo(241, 164, 227, 166)
      ..lineTo(226, 175)
      ..quadraticBezierTo(225, 178, 219, 179)
      ..quadraticBezierTo(229, 183, 222, 187)
      ..cubicTo(214, 192, 226, 206, 206, 208)
      ..lineTo(186, 207)
      ..cubicTo(169, 250, 247, 261, 274, 300)
      ..close();
    fill(head, 0xffdb815d);
    c.save();
    c.clipPath(head);
    fill(
      Path()
        ..moveTo(0, 20)
        ..lineTo(205, 20)
        ..cubicTo(250, 128, 122, 121, 160, 209)
        ..cubicTo(178, 251, 139, 261, 121, 318)
        ..lineTo(0, 320)
        ..close(),
      0xffb75540,
    );
    for (int i = 0; i < 18; i++) {
      final d = i * 6.5;
      line(
        Path()
          ..moveTo(45 + d, 57)
          ..cubicTo(180 + d, 127, 45 + d, 157, 110 + d, 231)
          ..quadraticBezierTo(138 + d, 263, 37 + d, 312),
        0x6ffbd8b4,
        .95,
      );
    }
    c.restore();
    c.save();
    c.translate(506, -14);
    c.scale(-1, 1.08);
    fill(head, 0xff205e55);
    c.clipPath(head);
    fill(
      Path()
        ..moveTo(65, 25)
        ..lineTo(226, 25)
        ..cubicTo(146, 98, 222, 160, 162, 210)
        ..quadraticBezierTo(130, 265, 231, 324)
        ..lineTo(45, 324)
        ..close(),
      0xff103f3b,
    );
    for (int i = 0; i < 22; i++) {
      final d = i * 6.0;
      line(
        Path()
          ..moveTo(32 + d, 48)
          ..cubicTo(157 + d, 132, 7 + d, 148, 69 + d, 232)
          ..quadraticBezierTo(124 + d, 273, 80 + d, 319),
        0x7bb5d8bb,
        .9,
      );
    }
    c.restore();
    line(
      Path()
        ..moveTo(199, 133)
        ..quadraticBezierTo(208, 138, 217, 132),
      0xff783d35,
      2,
    );
    line(
      Path()
        ..moveTo(289, 128)
        ..quadraticBezierTo(298, 134, 307, 127),
      0xffffdda1,
      2,
    );
    for (var i = 0; i < 7; i++) {
      final a = 3.0 + math.sin(i * 1.52).abs() * 16;
      line(
        Path()
          ..moveTo(234 + i * 6, 110 - a / 2)
          ..lineTo(234 + i * 6, 110 + a / 2),
        0xff246258,
        2,
      );
    }
    star(252, 62, 18, 0xfffff8dd);
    star(72, 113, 12, 0xff6a907c);
    star(401, 59, 12, 0xffb15a3e);
    star(113, 44, 7, 0xffe59f65);
    star(384, 94, 5, 0xffffefc3);
    fill(
      Path()
        ..moveTo(187, 307)
        ..cubicTo(250, 257, 369, 267, 455, 212)
        ..lineTo(455, 310)
        ..close(),
      0xff133f3d,
    );
    for (int i = 0; i < 8; i++) {
      line(
        Path()
          ..moveTo(174 + i * 22, 310)
          ..cubicTo(240 + i * 21, 260, 314 + i * 23, 300, 478, 215 + i * 7),
        0x81b3c8a9,
        .9,
      );
    }
    final rand = math.Random(7);
    for (int i = 0; i < 12000; i++) {
      c.drawCircle(
        Offset(rand.nextDouble() * 450, rand.nextDouble() * 300),
        .47,
        brush
          ..style = PaintingStyle.fill
          ..color = i % 2 == 0
              ? const Color(0x24ffffff)
              : const Color(0x1318332c),
      );
    }
    c.restore();
  }

  @override
  bool shouldRepaint(Portrait oldDelegate) => false;
}

class Cover extends CustomPainter {
  const Cover(this.gold);
  final bool gold;
  @override
  void paint(Canvas c, Size s) {
    c.drawColor(
      gold ? const Color(0xffa75039) : const Color(0xff15564e),
      BlendMode.src,
    );
    final p = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = .85
      ..color = const Color(0xacedcda4);
    c.translate(s.width * .53, s.height * .52);
    for (int i = 0; i < 24; i++) {
      c.drawOval(
        Rect.fromCenter(center: Offset.zero, width: 21 + i * .6, height: 59),
        p,
      );
      c.rotate(.13);
    }
    c.drawCircle(Offset.zero, 7, p..style = PaintingStyle.fill);
  }

  @override
  bool shouldRepaint(Cover oldDelegate) => gold != oldDelegate.gold;
}
