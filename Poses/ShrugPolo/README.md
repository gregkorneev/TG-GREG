# GREG · Пожимание плечами в поло

[Для Telegram](ShrugPolo.tgs) · [Плеер](index.html) · [After Effects](ShrugPolo.aep) · [Lottie JSON](Design/ShrugPolo.json) · [SVG](Design/ShrugPolo.svg) · [PNG](Design/ShrugPolo.png) · [WebP](Preview/ShrugPolo.webp)

![GREG в поло пожимает плечами](Preview/ShrugPolo.webp)

Тёмно-синее поло с открытым воротником, двумя пуговицами и короткими рукавами. Силуэт плавно сужается к талии. В библиотеке у позы одна карточка без переключателя одежды.

Холст 512 × 512, фон прозрачный, 60 кадров/с, цикл 3 секунды.

## Движение

- [Кадр 0](Tests/TGS-ShrugPolo-000.png) — ладони раскрыты, плечи приподняты.
- [Кадр 60](Tests/TGS-ShrugPolo-060.png) — кисти поворачиваются вниз, локти движутся к корпусу.
- [Кадр 90](Tests/TGS-ShrugPolo-090.png) — руки расслаблены.
- [Кадр 134](Tests/AE-ShrugPolo-134.png) — плечи снова подняты, левая и правая ладони проходят верхнюю точку с разницей в пять кадров.

## Исходники и сборка

[build.py](Source/build.py) задаёт поло и движение корпуса. [bare_arms.py](Source/bare_arms.py) строит каждую руку единым контуром от рукава до запястья. Снаружи локоть огибает плавная дуга, внутри остаётся мягкий сгиб. [motion.py](Source/motion.py) задаёт траектории суставов, [hands.py](Source/hands.py) управляет пальцами, [expression.py](Source/expression.py) отвечает за мимику. Воротник и палитра взяты из LaughPolo.

Из каталога сцены запустите `python3 -B Source/export.py` с установленным Node.js. В ZIP общие исходники находятся в `Source/Base`. Для полного выпуска добавьте `--adobe --render --compare`. Нужны py-aep, NumPy, Pillow, модуль render из DurovLab с tlottie и rlottie, а также After Effects с aerender.

[Проверка рук и поло](Tests/ShrugPolo.json) · [Воспроизведение](Tests/playback.json) · [Bodymovin-TG](Tests/Bodymovin-TG.json) · [Сверка с After Effects](Tests/AfterEffects.json) · [Контрольные суммы](Tests/SHA256SUMS)
