# Персонаж и анимация

[Начало](README.md) · [Файлы](catalog.md) · [Сборка](build.md)

## Где вносить изменения

Изменения для повторной сборки хранятся в Python и JSON палитры. Исходники создают Lottie JSON, из которого собираются TGS, AEP и SVG. AEP содержит редактируемые векторные слои, SVG показывает начальный кадр. Если художник правил AEP или SVG вручную, сохрани эту работу отдельно перед пересборкой. Обратного импорта в Python нет.

| Задача | Исходник и точка входа | Что проверить |
| --- | --- | --- |
| Пропорции, кривые, градиенты, родительские слои | [rig.py](../Standing/Source/rig.py) · `pt`, `bez`, `Scene.layer`, `Scene.paint`, `Scene.movie` | Все сцены, силуэт, порядок перекрытия |
| Лицо, волосы, взгляд и улыбка | [portrait.py](../Standing/Source/portrait.py) · `face`, `hair`, `eyes`, `features` | Профиль, поворот, моргание и подмигивание во всех сценах |
| Палитра Navy и детали одежды | [wardrobe.json](../Standing/Source/wardrobe.json), [tailoring.py](../Standing/Source/tailoring.py) | Пиджак, лацканы, галстук, красный платок |
| Heart, захват платка и взмах | [motion.py](../Heart/Source/motion.py) · `BLOCKING`, `Pose`, `pinch` · [arm.py](../Heart/Source/arm.py) · [hand.py](../Heart/Source/hand.py) | Совпадение запястья и манжеты, ткань между пальцами, возврат в карман |
| Превращение и пульсация сердца | [silk.py](../Heart/Source/silk.py) · `FLIGHT`, `STRETCH`, `TRANSFORM` · [contact.py](../Heart/Source/contact.py) | Кадры 0, 27, 72, 96, 123, 134, 153. При парении есть просвет до ладони, блики внутри силуэта |
| Стойка в джемпере и джинсах | [knit.py](../Casual/Source/knit.py) · [denim.py](../Casual/Source/denim.py) · [sleeves.py](../Casual/Source/sleeves.py) | Воротник, короткая молния и белый вырез, край кармана, перекрытие кисти манжетой |
| Стойка, руки в карманах | [Standing/Source/build.py](../Standing/Source/build.py) · `build` → `outfit`, `face` | Посадка рукавов и неподвижные стопы |
| Стоя с лайком | [build.py](../Like/Source/build.py) · `rotate_cycle`, [gesture.py](../Like/Source/gesture.py) · `arm`, [hand.py](../Like/Source/hand.py) · `hand`, `FOLD` | На кадре 0 палец поднят, на 90 кисть в кармане, на 157 видны лучи |
| Наклон и поворот к зрителю за ноутбуком | [character.py](../Seated/Source/character.py) · `body`, `TIMING`, `retime`, `portrait` | Подбородок над воротником, взгляд от экрана к зрителю |
| Набор текста | [typing_pose.py](../Seated/Source/typing_pose.py) · `arm`, `finger_joint`, `fingers` | Кисть остаётся связана с предплечьем, пальцы попадают на клавиши |
| Ноги, кресло и компьютер | [legs.py](../Seated/Source/legs.py), [chair.py](../Seated/Source/chair.py), [laptop.py](../Seated/Source/laptop.py) | Контакт колена с крышкой, опорная стопа, подлокотник |
| Анфас за iPad и AirPods Pro | [reader.py](../Tablet/Source/reader.py) · `frontal`, `HEAD`, `LOOK`, `earbud` | Видны оба глаза, корпуса наушников находятся в ушных раковинах |
| Захват Apple Pencil и письмо | [writing.py](../Tablet/Source/writing.py) · `MOTION`, `REACH`, `CURL` | Кадры 0, 43, 90, 145 и 179. На стыке стилус неподвижен |
| Планшет, камера и клавиатура | [hardware.py](../Tablet/Source/hardware.py) · `tablet`, `camera`, `keyboard` | Одна камера справа, основание совпадает с шириной планшета у сгиба |
| Колпак и бородка | [cap.py](../Holiday/Source/cap.py) · `portrait`, `retime`, `hat`, `beard` | Колпак надвинут на лоб, брови и улыбка видны. Оставить бородку без усов |
| Шуба и хлопушка | [winter.py](../Holiday/Source/winter.py), [popper.py](../Holiday/Source/popper.py) | Кисти берутся за хлопушку до кадра 86. Стопы неподвижны |
| Вспышка и конфетти | [confetti.py](../Holiday/Source/confetti.py) · `FAR`, `NEAR`, `fan`, `burst`, `glints` | Конфетти не перекрывают глаза и исчезают до стыка |

## Что важно при правке

- Координаты рисунка заданы на сетке референсов 1254 × 1254. Функция `pt` переводит их в холст 512 × 512. [Heart](../Heart/Source/base.py), [Seated](../Seated/Source/base.py), [Tablet](../Tablet/Source/base.py), [Like](../Like/Source/base.py) и [Holiday](../Holiday/Source/base.py) меняют параметры кадрирования и каталог вывода модуля `rig`. Запускай сборки разными процессами, как в [проверке проекта](../tools/check.py).
- В [Seated/Source/build.py](../Seated/Source/build.py) объекты рисуются от заднего плана к переднему. `Scene.movie` разворачивает порядок слоёв для Lottie. В итоговом списке `Knee in front` располагается выше `MacBook lid`.
- В сидячей позе `Forearm` управляет `Typing wrist`, к которому привязаны `Key index`, `Key middle` и `Key ring`. Нажатия чередуются и прерываются на кадрах 50–118. Основание кресла, опорная стопа и обе части ноутбука неподвижны. Эти условия проверяет `verify_seated_rig`.
- [Heart](../Heart/Source/build.py) использует лицо и костюм Standing и сдвиг цикла на 64 кадра, как в Like. Слой `Breast pocket` рисует обтачку кармана. Весь путь от платка до сердца проходит один слой `Silk heart` с тремя формами контура. Не добавляй второй платок из `tailoring.pocket`. Большой палец перед тканью, указательный за ней. `Orbit elbow` управляет предплечьем, манжетой и кистью. При изменении траектории сверь захват, видимость платка и зазор у подбородка по [отчёту](../Heart/Tests/Heart.json).
- [Casual](../Casual/Source/build.py) сохраняет сетку Standing, а [base.py](../Casual/Source/base.py) меняет каталог вывода. Голова и воротник следуют за слоем `Pullover`. Кисть движется по цепочке `Pullover → Relaxed sleeve → Loose hand` с небольшой задержкой. Манжета расположена перед кистью. Слои джинсов и обуви неподвижны. Эти связи и цикл поворота язычка молнии проверяет `verify_casual_rig`.
- [Like](../Like/Source/build.py) использует мимику и крой Standing. `START = 64` переносит начало общего движения на поворот к зрителю. Ключи руки заданы сразу во времени Like. Цепочка `Jacket → Raised sleeve → Forearm → Palm` задаёт движение. В итоговом JSON слой `Trousers` находится выше кисти, `Cuff` прикрывает край запястья. Для проверки используй `verify_like_rig`.
- В [Tablet](../Tablet/Source/build.py) общий портрет закреплён в положении анфас по ключам около кадра 54 оригинала. `Orbit Grip` ведёт кисть и стилус, `Orbit Pencil` задаёт наклон. Слой `Pencil grip` находится перед стилусом, `Writing hand` за ним. Планшет закрывает нижнюю часть кисти. Посадку наушников, ширину основания, связи слоёв и возврат стилуса контролирует `verify_tablet_rig`.
- В [Holiday](../Holiday/Source/build.py) слой `Velvet cap` закреплён на `Head` и опущен на 72 единицы рисунка, бородка следует за `Smile`. При изменении поворота проверь края опушки на кадрах 0, 60, 90 и 131. Хлопушка привязана к правой варежке, левая поднимается к ней. В момент хлопка проверь совпадение `ORIGIN` с краем трубки. Дальние конфетти рисуются позади головы.
- У анимированного контура сохраняй число и порядок вершин. Времена ключей должны возрастать, начальное и конечное значения совпадать. На стыке цикла просмотри кадры 179 → 0 → 1. Сравни исходный ракурс, поворот и подмигивание с [контрольными кадрами стоя](../Standing/Tests/), [с сердцем](../Heart/Tests/), [в джемпере](../Casual/Tests/), [с лайком](../Like/Tests/), [за ноутбуком](../Seated/Tests/), [за iPad](../Tablet/Tests/) и [с хлопушкой](../Holiday/Tests/).

Подробная хореография есть в описаниях [Standing](../Standing/README.md), [Heart](../Heart/README.md), [Casual](../Casual/README.md), [Like](../Like/README.md), [Seated](../Seated/README.md), [Tablet](../Tablet/README.md) и [Holiday](../Holiday/README.md). Для новой позы добавь отдельный каталог с исходниками, сборкой, проверками и результатами. Добавь позу в конец `MODELS` в [tools/check.py](../tools/check.py), настрой её пересборку и браузерный тест. Опиши движение в вики. После упаковки запусти `make wiki` и проверь новую карточку в [библиотеке](../index.html). Корневой README при этом менять не нужно.
