# GREG · За MacBook Pro Silver

[TGS для Telegram](MacBookProSilver.tgs) · [Плеер](index.html) · [After Effects](MacBook.aep) · [Lottie JSON](Design/MacBookProSilver.json) · [SVG](Design/MacBookProSilver.svg) · [PNG](Design/MacBookProSilver.png) · [WebP](Preview/MacBookProSilver.webp)

![GREG за серебристым MacBook Pro](Preview/MacBookProSilver.webp)

Вид спереди. За крышкой видны лицо GREG, наушники AirPods Pro и края тёмно-синих рукавов. Кисти и клавиатура скрыты. Ритм набора передают движения рукавов. Голова следует за взглядом с небольшой задержкой. На короткой паузе GREG поднимает глаза и улыбается.

Композиция **MacBookProSilver** в проекте **MacBook.aep**. Прозрачный холст 512 × 512, 60 кадров/с, цикл 3 секунды.

## Движение

| Кадры | Действие | Контроль |
| --- | --- | --- |
| 0–38 | Чтение строки, набор и моргание | [0](Tests/TGS-MacBookProSilver-000.png) · [38](Tests/TGS-MacBookProSilver-038.png) |
| 39–83 | Глаза возвращаются к началу строки, плечи двигаются в ритме набора | [60](Tests/TGS-MacBookProSilver-060.png) · [83](Tests/TGS-MacBookProSilver-083.png) |
| 84–117 | Пауза, взгляд поверх экрана, наклон головы и улыбка | [99](Tests/TGS-MacBookProSilver-099.png) · [114](Tests/TGS-MacBookProSilver-114.png) |
| 118–179 | После моргания GREG снова смотрит на экран и печатает | [135](Tests/TGS-MacBookProSilver-135.png) · [179](Tests/TGS-MacBookProSilver-179.png) |

## Редактирование

- [focus.py](Source/focus.py) берёт анфас и форму наушников из общих модулей. `HEAD` управляет наклоном и приближением, `LOOK` задаёт направление взгляда, `BLINKS` задаёт движение век.
- [sleeves.py](Source/sleeves.py) хранит два ритма нажатий в `STROKES`. Левый и правый рукава двигаются независимо.
- [silver.py](Source/silver.py) рисует корпус, тонкий шарнир, фаски и светлый знак на крышке. Положение корпуса и знака фиксировано. По верхней грани проходит слабый блик.
- [framing.py](Source/framing.py) проверяет неподвижность корпуса, расстояние от глаз и наушников до экрана, положение подбородка и видимость улыбки. Отдельно измеряются силуэты глаз и знака в размерах 20, 32, 64 и 100 px.

## Сборка

Из папки сцены выполни `python3 -B Source/export.py` с Python 3.9+ и Node.js 22. Сохрани ручные правки до пересборки. В клоне используются модули из `../Standing/Source` и `../Tablet/Source/reader.py`. В ZIP они собраны в `Source/Base`.

Для AEP добавь `--adobe` с py-aep 0.21.0. Для рендеров и отчёта о кадрировании нужен `--render` с NumPy, Pillow и модулем render из DurovLab с библиотеками tlottie и rlottie. Для сверки через aerender добавь `--compare`.

[Кадрирование](Tests/MacBook.json) · [Воспроизведение](Tests/playback.json) · [Bodymovin-TG](Tests/Bodymovin-TG.json) · [Покадровая сверка с After Effects](Tests/AfterEffects.json) · [Контрольные суммы](Tests/SHA256SUMS)
