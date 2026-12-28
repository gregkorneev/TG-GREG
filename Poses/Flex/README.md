# GREG Flex · Показывает силу 💪

[Для Telegram](Flex.tgs) · [Плеер](index.html) · [After Effects](Flex.aep) · [Lottie JSON](Design/Flex.json) · [SVG](Design/Flex.svg) · [PNG](Design/Flex.png) · [WebP](Preview/Flex.webp)

![GREG показывает бицепс и подмигивает](Preview/Flex.webp)

Крупный план по пояс. Тёмно-синее поло с открытым воротником и двумя пуговицами на планке. Холст 512 × 512, фон прозрачный, 60 кадров/с, цикл 3 секунды.

## Движение

- **0–51.** В первом кадре GREG уже показывает бицепс. Свободная рука упирается в бок. На кадрах 25–34 GREG подмигивает.
- **52–107.** Взгляд смещается к руке. Локоть опускается, бицепс расслабляется, кисть поворачивается наружу.
- **108–135.** Сначала поднимается локоть, затем кулак движется к голове. Верхний контур мышцы и блики меняют форму.
- **136–179.** Плечо опускается на несколько пикселей, улыбка сохраняется. Ключ на границе 180 совпадает с началом цикла.

## Правка и сборка

[flex.py](Source/flex.py) задаёт углы плеча, предплечья и кисти и форму бицепса. [outfit.py](Source/outfit.py) отвечает за поло, корпус и вторую руку. [performance.py](Source/performance.py) управляет головой и мимикой.

Из этой папки запустите `python3 -B Source/export.py` с установленным Node.js. Команда обновит TGS, JSON, SVG и плеер. В репозитории общие модули берутся из соседних сцен, в ZIP они собраны в `Source/Base`.

Для выпуска выполните `python3 -B Source/export.py --adobe --render --compare`. Понадобятся py-aep, NumPy, Pillow, модуль render из DurovLab/tools с tlottie и rlottie в пути импорта Python, а также After Effects с aerender. [Проверка жеста](Source/check_flex.py) измеряет перекрытие контуров, расстояние от кулака до головы и перемещение кулака на стыке цикла.

[Жест](Tests/Flex.json) · [Bodymovin-TG](Tests/Bodymovin-TG.json) · [Воспроизведение](Tests/playback.json) · [Сверка с After Effects](Tests/AfterEffects.json) · [Контрольные суммы](Tests/SHA256SUMS)
