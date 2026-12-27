# За iPad Air

[Стикер iPadAir.tgs](iPadAir.tgs) · [Плеер](index.html) · [After Effects](Tablet.aep) · [SVG](Design/iPadAir.svg) · [PNG](Design/iPadAir.png) · [Lottie JSON](Design/iPadAir.json)

Персонаж читает, снимает Apple Pencil с верхней грани iPad Air, делает несколько штрихов и возвращает стилус на место. Планшет стоит на Magic Keyboard. При наклоне головы AirPods Pro движутся вместе с ушами.

![Работа за iPad Air](Preview/iPadAir.webp)

В пак добавляется только **iPadAir.tgs**. У стикера прозрачный фон, 512 × 512 пикселей и 60 кадров/с. Цикл длится 3 секунды. В [превью WebP](Preview/iPadAir.webp) частота составляет 30 кадров/с. В локальном плеере пробел ставит анимацию на паузу, стрелки переключают кадры.

## Движение и слои

В [Tablet.aep](Tablet.aep) откройте композицию **iPadAir**. В ней 23 векторных слоя и 4 управляющих. [SVG для Illustrator](Design/iPadAir.svg) показывает первый кадр. Пальцы и грифель во время письма частично скрыты за планшетом, как при взгляде со стороны задней камеры.

| Кадры | Действие | Основные слои |
| --- | --- | --- |
| 0–27 | Взгляд проходит по строке, глаза моргают | Head, Eye L/R, Lid L/R |
| 28–43 | Кисть поднимается, пальцы обхватывают стилус | Writing hand, Pencil grip |
| 44–66 | Apple Pencil приподнимается и поворачивается к экрану | Orbit Grip, Orbit Pencil, Apple Pencil |
| 67–123 | Две серии коротких штрихов с переносом руки | Orbit Grip, Writing hand, Head |
| 124–145 | Подъём взгляда и возврат стилуса на верхнюю грань | Smile, Orbit Pencil, Apple Pencil |
| 146–179 | Рука опускается за планшет, персонаж снова читает | Pencil grip, Writing hand, Head |

## Пересборка

Сохраните ручные изменения в AEP и SVG отдельно. В папке с этим файлом выполните `python3 -B Source/export.py` с Python 3.9+ и Node.js 22. Команда создаёт JSON, TGS, SVG, плеер и [отчёт Bodymovin-TG](Tests/Bodymovin-TG.json). Общие исходники и лицензии находятся в `../Standing/Source` в репозитории и в `Source/Base` в ZIP.

- [reader.py](Source/reader.py) берёт анфас из модели Standing, задаёт наклоны головы, взгляд, моргание и посадку наушников.
- [writing.py](Source/writing.py) задаёт движение кисти, изгиб пальцев, угол и видимую длину стилуса.
- [hardware.py](Source/hardware.py) рисует корпус с одной камерой и клавиатуру. Края основания совпадают с нижними углами планшета у шарнира.

Флаг `--adobe` пересобирает AEP через py-aep 0.21.0. Флаг `--render` обновляет PNG, WebP и [отчёт tlottie и rlottie](Tests/playback.json). Для рендера нужны NumPy, Pillow, модуль `render.py` в `PYTHONPATH` и нативные библиотеки из локального каталога `DurovLab/tools`. Флаг `--compare` запускает aerender и [сравнивает 180 кадров с tlottie](Tests/AfterEffects.json). При необходимости настройте `AERENDER` и `TEMPLATE`.

Проверки выполнены локально. В Telegram стикер не отправлялся.
