# Сборка, проверка и выпуск

[Начало](README.md) · [Карта модели](animation.md) · [Каталог](catalog.md)

## Какая проверка нужна

| Что изменилось | Что запустить |
| --- | --- |
| Вики или описание | `make wiki`, просмотреть изменения и выполнить `make check-wiki` |
| Библиотека скинов | `make library`, `node work/qa-library.cjs` и `make check` |
| Исходники общей модели или экспортёров | Пересобрать все сцены и сравнить результаты |
| Форма, движение или слои | Обновить затронутые AEP, PNG, WebP и отчёты. Проверить все кадры в tlottie, rlottie и After Effects |
| Плеер или SVG | Из папки соответствующей позы выполнить `node ../../work/qa.cjs` с Playwright и Chromium. Можно задать `CHROMIUM` и `QA_OUTPUT` |
| Любое завершённое изменение | `make check` из корня. После коммита и слияния выполнить `make publish` по [AGENTS.md](../AGENTS.md) |

[Makefile](../Makefile) запускает проверку вики и [tools/check.py](../tools/check.py). Для неё достаточно Make, Python 3.9+ и Node.js 22. Она проверяет сохранённые отчёты, манифесты и все архивы в `releases/`, заново собирает в отдельных временных папках JSON, TGS, SVG, HTML и отчёт Bodymovin-TG. Сравнение побайтовое. Для нового рендера After Effects нужны отдельные команды ниже.

## Рисунок Джоя

Для новогоднего свитера замени `JoyStanding` на `JoyKnit` во всех командах этого раздела. Один кадр в `STILLS` отключает воспроизведение. Команда `python3 -B Poses/JoyStanding/Source/draw.py` создаёт JSON и TGS. Для проверки в обоих движках и обновления PNG и WebP нужны зависимости рендера.

```sh
PYTHONPATH=DurovLab/tools:tools python3 -B - <<'PYTHON'
from pathlib import Path
from PIL import Image
from preview_imports import preview
folder = Path("Poses/JoyStanding")
preview(folder, folder.name)
Image.open(folder / "Tests/TGS-JoyStanding-000.png").save(folder / "Preview/JoyStanding.webp", lossless=True)
PYTHON
```

После сверки рисунка обнови `Tests/SHA256SUMS`. При `make check` генератор сравнивает рисунок с JSON.

### Игра с мячиком

Из корня выполни `python3 -B Poses/JoyBall/Source/draw.py`, затем `PYTHONPATH=DurovLab/tools:tools python3 -B Poses/JoyBall/Source/preview.py`. Вторая команда проверяет все 180 кадров двумя движками, сохраняет PNG и анимированный WebP при 30 кадрах/с. Сверь рендеры и обнови манифест сцены перед `make wiki`.

### Снежинка на носу

После сборки JoyKnit выполни `python3 -B Poses/JoySnow/Source/draw.py` и `PYTHONPATH=DurovLab/tools:tools python3 -B Poses/JoySnow/Source/preview.py`. Проверка сравнивает силуэты в tlottie и rlottie на всех 180 кадрах и проверяет переход с последнего кадра на первый в обоих движках. Сверь обложку, кадр 34 и WebP, затем обнови `Poses/JoySnow/Tests/SHA256SUMS` перед `make wiki`.

## Локальная библиотека скинов

Готовая страница [index.html](../index.html) открывается с диска. В неё встроены TGS, первые кадры, значки и tlottie WASM. Ссылки на AEP, SVG, PNG, JSON, WebP и ZIP ведут в соседние папки. Сервер не требуется.

- Проекты находятся в [Poses](../Poses/). В реестре указывай имя подпапки без префикса `Poses/`. Источник списка — `MODELS` в [tools/check.py](../tools/check.py). Добавляй новые пары каталога и композиции в конец списка, чтобы сохранить номера. При открытии выбран последний добавленный скин. В карточке представлены текущая анимация и ссылки на её ZIP из `releases/`, начиная с последнего выпуска. Для [ShrugPolo](../Poses/ShrugPolo/ShrugPolo.tgs) и [HeartHands](../Poses/HeartHands/HeartHands.tgs) хранится по одному актуальному архиву. `make check` сверяет TGS в каждом архиве с файлом соответствующей сцены.
- Привязка к персонажу задана в `CHARACTERS` в [tools/check.py](../tools/check.py). Для сцен GREG действует значение по умолчанию. Для остальных укажи папку сцены и кортеж имён участников. Поле `character` задаёт подпись, массив `characters` в HTML позволяет найти общую сцену по каждому персонажу. Все варианты стопки должны иметь одинаковый состав участников.
- В `POSE_STACKS` в [tools/library.py](../tools/library.py) перечисляй только позы с несколькими костюмами. Ключ задаёт название позы, значение — имена папок из `MODELS` в порядке показа. Для «Стоя» это `("Standing", "Casual")`, для «Хохота» — `("LaughPolo", "Laugh")`, для «Джой стоит» — `("JoyKnit", "JoyStanding")`. Первый вариант служит обложкой, пока пользователь не выбрал другой. Подписи переключателей берутся из `h1` плееров сцен. Если заголовок совпадает с названием позы, укажи одежду в `OUTFIT_TITLES`, как для Laugh. При поиске по полному имени анимации точное совпадение имеет приоритет. Каждый скин может входить только в одну стопку.
- Новые действия получают собственные карточки автоматически. Положение стопки определяется её самым новым скином. Поиск и фильтр применяются к каждому костюму отдельно. Номер, ссылки и скачиваемый TGS соответствуют выбранному образу. [Каталог файлов](catalog.md) сохраняет отдельные записи всех экспортов.
- [Генератор](../tools/library.py) берёт заголовок, действие и описание из `h1`, `h2` и `p.sub` плеера сцены, обложку из контрольного PNG кадра 0, категории из названий слоёв и метрики из отчётов. Архивы он получает из [генератора каталога](../tools/wiki.py). Коллекция DurovLab в данные не входит.
- Редактируй [шаблон](../library/template.html), [стили](../library/style.css) и [плеер](../library/player.js). Базовая сетка использует [стили DurovLab](../DurovLab/report/style.css). Лицензии [tlottie](../Poses/Standing/Source/LICENSE-tlottie) и [Lucide](../library/icons/LICENSE) встроены в страницу.
- `make library` и `make wiki` пересобирают корневой HTML и [каталог](catalog.md) вместе. Сохраняй их в том же коммите, что и изменённые экспорты. `make check-wiki` сверяет результаты без перезаписи, эта проверка входит в `make publish`.
- Для [теста библиотеки](../work/qa-library.cjs) нужны Node.js, Playwright и Chromium. Выполни `node work/qa-library.cjs` в корне проекта. При необходимости задай `NODE_PATH`, `CHROMIUM` и `QA_OUTPUT`. Тест загружает HTML из памяти без сети, проверяет воспроизведение, поиск, фильтры, мобильную вёрстку и сравнивает скачанные TGS с оригиналами. См. [отчёт о проверке интерфейса](design-qa.md).

## Готовые анимации

Для сцен из `IMPORTS` в [реестре](../tools/check.py) храним полученные TGS, распакованные Lottie JSON, превью и локальные проверки. Названия и описания берём из `IMPORT_TITLES` в [генераторе](../tools/library.py). В карточках доступны только существующие форматы. Для этих сцен нет проекта After Effects и архива выпуска.

`make check` проверяет все суммы, размер TGS, точное совпадение распакованных байтов с JSON и отчёты tlottie и rlottie. Повторное сжатие через Bodymovin-TG выполняется во временной папке. JSON после сжатия должен сохранить данные композиции. Это позволяет оставить исходный TGS без изменений.

Чтобы заново получить кадр 0 и отчёты по всем кадрам, подготовь обе библиотеки рендера, NumPy и Pillow по разделу «Полная проверка движения». Затем выполни `PYTHONPATH=DurovLab/tools python3 -B tools/preview_imports.py`. Сверь изменения в `Tests` перед обновлением контрольных сумм.

## Пересборка

Команды выполняются от корня клона и перезаписывают результаты. Перед запуском проверь `git status -sb` и сохрани ручные изменения. Для проверки без перезаписи используй `make check`.

**Стоя.** [build.py](../Poses/Standing/Source/build.py) создаёт JSON и промежуточный gzip. Финальный TGS формирует [pack.cjs](../Poses/Standing/Source/pack.cjs) через Bodymovin-TG. Плеер собирается последним, потому что в него встраивается готовый TGS.

~~~sh
python3 -B Poses/Standing/Source/build.py
node Poses/Standing/Source/pack.cjs
python3 -B Poses/Standing/Source/illustrator.py
python3 -B Poses/Standing/Source/player.py
~~~

**Остальные сцены.** Экспортёры [ShrugPolo](../Poses/ShrugPolo/Source/export.py), [KseniaWave](../Poses/KseniaWave/Source/export.py), [Flex](../Poses/Flex/Source/export.py), [LaughPolo](../Poses/LaughPolo/Source/export.py), [Laugh](../Poses/Laugh/Source/export.py), [Tree](../Poses/Tree/Source/export.py), [MacBook](../Poses/MacBook/Source/export.py), [Heart](../Poses/Heart/Source/export.py), [Casual](../Poses/Casual/Source/export.py), [Tablet](../Poses/Tablet/Source/export.py), [Like](../Poses/Like/Source/export.py), [Seated](../Poses/Seated/Source/export.py) и [Holiday](../Poses/Holiday/Source/export.py) выполняют все шаги векторной сборки. В репозитории они читают общие модули из `Poses/Standing/Source`. Отдельный архив содержит их копию в `Source/Base`. Для MacBook туда же включён [reader.py](../Poses/Tablet/Source/reader.py) из Tablet. В Tree также входят `cap.py`, `winter.py`, `popper.py` и `confetti.py` из Holiday и `motion.py` из Heart. В Laugh входят `knit.py` из Casual и `reader.py` из Tablet. LaughPolo также использует `sweater.py`, `joy.py` и `check_laugh.py` из Laugh. Для Flex нужны `reader.py`, `knit.py`, `sweater.py`, `check_laugh.py`, `polo.py` и `motion.py`. В ShrugPolo модули движения, рук, лица и проверки зазоров находятся в самой сцене. Для сборки также нужны `polo.py` из LaughPolo, `sweater.py` из Laugh и `knit.py` из Casual. Дополнительные модули для архива и временной пересборки перечислены в `EXTRA_SOURCES` в [tools/check.py](../tools/check.py).

~~~sh
python3 -B Poses/Seated/Source/export.py
python3 -B Poses/Holiday/Source/export.py
python3 -B Poses/Tree/Source/export.py
python3 -B Poses/Laugh/Source/export.py
python3 -B Poses/LaughPolo/Source/export.py
python3 -B Poses/Flex/Source/export.py
python3 -B Poses/KseniaWave/Source/export.py
python3 -B Poses/Like/Source/export.py
python3 -B Poses/Tablet/Source/export.py
python3 -B Poses/Casual/Source/export.py
python3 -B Poses/Heart/Source/export.py
python3 -B Poses/ShrugPolo/Source/export.py
python3 -B Poses/MacBook/Source/export.py
~~~

### Сердце руками

[Экспортёр HeartHands](../Poses/HeartHands/Source/export.py) использует `reader.py` из Tablet и `motion.py` из Heart. Выполни `python3 -B Poses/HeartHands/Source/export.py` для векторов. Добавь `--adobe --render --compare` в окружении из следующего раздела для полной проверки. [Проверка жеста](../Poses/HeartHands/Source/check_gesture.py) сверяет полный рост в кадрах 0 и 179 и поясной план в кадрах 74 и 107. Она измеряет подъём кистей до касания на кадре 56 при фиксированном масштабе, перекрытие у плеч, рукавов и запястий, зазор до лица, касание пальцев сверху и снизу, два пика пульса и видимость сердца от 20 до 512 пикселей. В `min_red_between_beats` записан минимум видимых красных пикселей за кадры 74–107. Для 20 × 20 порог равен 4, для 32 × 32 — 12. На первом пике при 32 × 32 нужно не менее 16. Пара `joined_span_px` показывает минимальную и максимальную ширину сомкнутых кистей с отключённым приближением. Допуск по ширине до 125 пикселей с изменением не более 4 пикселей в пределах жеста. [Отчёт](../Poses/HeartHands/Tests/HeartHands.json) привязан к SHA-256 TGS.

### Совместная сцена «Украшаем ёлку»

[Экспортёр Together](../Poses/Together/Source/export.py) использует слои из `Tree/Design/Tree.json`, `KseniaWave/Design/Ksenia-wave.json` и интерполяцию из `Heart/Source/motion.py` внутри `Poses`. При изменении этих файлов проверь также Together. В архиве выпуска все три файла находятся в `Source/Base`.

Для векторной сборки выполни `python3 -B Poses/Together/Source/export.py`. Для полной проверки в окружении из следующего раздела добавь `--adobe --render --compare`. [Отчёт](../Poses/Together/Tests/Together.json) фиксирует контакт каждой руки со звездой, просвет после отпускания, стыки рук, видимость глаз и включение огней. Для каждой варежки Грега проверяется максимальное смещение её центра за кадр и отдельно переход с кадра 179 на 0. В [проверке](../tools/check.py) за эту сцену отвечает `verify_together`.

## Полная проверка движения

На Mac для полной проверки использовались Python 3.12, py-aep 0.21.0, NumPy, Pillow и After Effects. [render.py](../DurovLab/tools/render.py) загружает локальные библиотеки tlottie и rlottie. В свежем клоне библиотек нет. Их сборка описана в [методике DurovLab](../DurovLab/REPRODUCE.md). Настрой переменные `AERENDER` и `TEMPLATE`, если отличаются путь к aerender и имя шаблона TIFF с альфа-каналом.

После векторной сборки запускай только блоки для затронутых поз. Интерпретатор должен видеть указанные пакеты.

~~~sh
export PYTHONPATH="$PWD/DurovLab/tools${PYTHONPATH:+:$PYTHONPATH}"

# Standing
python3 -B Poses/Standing/Source/adobe.py
python3 -B Poses/Standing/Source/preview.py
python3 -B Poses/Standing/Source/after_effects_check.py

# Seated
python3 -B Poses/Seated/Source/export.py --adobe --render --compare

# Like
python3 -B Poses/Like/Source/export.py --adobe --render --compare

# MacBook
python3 -B Poses/MacBook/Source/export.py --adobe --render --compare

# ShrugPolo
python3 -B Poses/ShrugPolo/Source/export.py --adobe --render --compare

# Heart
python3 -B Poses/Heart/Source/export.py --adobe --render --compare

# Casual
python3 -B Poses/Casual/Source/export.py --adobe --render --compare

# Tablet
python3 -B Poses/Tablet/Source/export.py --adobe --render --compare

# KseniaWave
python3 -B Poses/KseniaWave/Source/export.py --adobe --render --compare

# Flex
python3 -B Poses/Flex/Source/export.py --adobe --render --compare

# LaughPolo
python3 -B Poses/LaughPolo/Source/export.py --adobe --render --compare

# Laugh
python3 -B Poses/Laugh/Source/export.py --adobe --render --compare

# Tree
python3 -B Poses/Tree/Source/export.py --adobe --render --compare

# Holiday
python3 -B Poses/Holiday/Source/export.py --adobe --render --compare
~~~

Порог размера в проекте составляет 65 536 байт. [Проверка анимации](../Poses/Standing/Source/preview.py) контролирует отсутствие пустых кадров, поля и плавность стыка. [Сверка с AE](../Poses/Standing/Source/after_effects_check.py) сохраняет результаты по каждому кадру. Для каждого кадра `make check` требует совпадение силуэтов (IoU) от 0,99 и среднюю абсолютную ошибку RGB меньше 1 на шкале 0–255.

Для Ксении файл `Ksenia-wave.tgs` сохраняет имя композиции `Ksenia wave`. Его задают `COMPOSITION` в [base.py](../Poses/KseniaWave/Source/base.py) и `COMPOSITIONS` в реестре. Проверяй 143 различных кадра, точное совпадение начала и конца цикла и независимое движение кисти и предплечья. Для слоя Glint поворот сбрасывается при нулевой непрозрачности. Проверка разрешает такой сброс только явно указанному слою без дочерних слоёв.

В Flex при `--render` [check_flex.py](../Poses/Flex/Source/check_flex.py) сравнивает площади силуэтов рук для каждого кадра (`area_ratio_right_to_left`, допуск 5% для кистей и предплечий, 15% для рук целиком) и измеряет зазор между кулаком и головой, перекрытия суставов, ход кисти и стык цикла. В миниатюре 32 × 32 кулак занимает от 7 до 12 пикселей при пороге непрозрачности 50%. Проверка `steady_gaze` фиксирует голову в копии сцены и сравнивает силуэты открытых глаз с кадром 0. За пределами моргания и подмигивания они должны совпадать. `verify_flex_rig` сверяет [отчёт](../Poses/Flex/Tests/Flex.json) с TGS. В обоих слоях `Fist L` и `Fist R` тыльная сторона кисти должна перекрывать большой палец. Поворот запястья относительно предплечья ограничен 5°. `verify_polo` проверяет две пуговицы у обоих образов в поло.

В LaughPolo при `--render` запускается [check_polo.py](../Poses/LaughPolo/Source/check_polo.py). В [отчёте](../Poses/LaughPolo/Tests/LaughPolo.json) проверь видимость воротника и пуговиц, перекрытие контуров в локтях и запястьях. `verify_laugh_polo` сверяет движения и рисунок лица с Laugh по именам слоёв.

В Laugh опция `--render` запускает [check_laugh.py](../Poses/Laugh/Source/check_laugh.py). В [отчёте](../Poses/Laugh/Tests/Laugh.json) проверь различимость улыбки и прищура при 32 пикселях, раскрытие глаз на вдохе, перекрытие запястий манжетами и смещение головы на стыке петли.

В Tree опция `--render` запускает [check_tree.py](../Poses/Tree/Source/check_tree.py). В [отчёте](../Poses/Tree/Tests/Tree.json) проверь захват звезды и хлопушки, стык движения варежки, видимость глаз, порядок зажигания огней и силуэты ёлки и звезды при 32 пикселях.

Для MacBook опция `--render` запускает [framing.py](../Poses/MacBook/Source/framing.py). В [отчёте](../Poses/MacBook/Tests/MacBook.json) проверяй зазор от кромки экрана до глаз и наушников, видимость улыбки и неподвижность корпуса.

Для ShrugPolo [check_polo_shrug.py](../Poses/ShrugPolo/Source/check_polo_shrug.py) проверяет оба запястья, стыки коротких рукавов, размеры поло и пуговицы. `verify_shrug_polo` сверяет [отчёт](../Poses/ShrugPolo/Tests/ShrugPolo.json) с TGS и проверяет амплитуду жеста и очерёдность движения рук.

Модуль [clearance.py](../Poses/ShrugPolo/Source/clearance.py) рендерит слои раздельно с сохранением иерархии. Проверяются зазор в четыре пикселя между кистями и лицом, смещение кисти к корпусу и шаг между кадрами, включая стык 179 → 0. Половину пути по высоте плечо должно проходить раньше кисти как минимум на три кадра в обе стороны.

Для Heart при `--render` дополнительно запускается [contact.py](../Poses/Heart/Source/contact.py). Он проверяет готовый TGS по слоям и измеряет видимость сердца в четырёх размерах. При правках руки или платка сверь [отчёт](../Poses/Heart/Tests/Heart.json) и [контрольные кадры](../Poses/Heart/Tests/). Для отдельного запуска используй `python3 -B Poses/Heart/Source/contact.py` в том же окружении.

## Перед выпуском

1. Сравни результаты с референсом и предыдущей версией. Если отчёт устарел, пересоздай его. Проверь, что обязательные файлы перечислены в `Tests/SHA256SUMS` каждой изменённой позы. После проверки обнови суммы только для намеренных изменений, включая изменённые исходники.
2. Для ZIP версий HeartHands, Together, ShrugPolo, KseniaWave, Flex, LaughPolo, Laugh, Tree, MacBook, Heart, Casual, Seated, Like, Tablet и Holiday [упаковщик](../tools/package_seated.py) принимает следующий свободный номер и обновляет манифест. Например, `python3 -B tools/package_seated.py 3 --pose Holiday` создаёт `Holiday-v3.zip`. По умолчанию выбрана Seated. Для Standing отдельного упаковщика в репозитории пока нет. В каталог автоматически попадают архивы с именами вида `Seated-v2.zip`. Проверь сборку распакованного ZIP отдельно.
3. Обнови страницы, выполни `make wiki`, затем `make check`. Если каталог устарел, сравни исходный TGS, [отчёты Standing](../Poses/Standing/Tests/), [отчёты Flex](../Poses/Flex/Tests/), [отчёты LaughPolo](../Poses/LaughPolo/Tests/), [отчёты Laugh](../Poses/Laugh/Tests/), [отчёты Tree](../Poses/Tree/Tests/), [отчёты MacBook](../Poses/MacBook/Tests/), [отчёты ShrugPolo](../Poses/ShrugPolo/Tests/), [отчёты Heart](../Poses/Heart/Tests/), [отчёты Casual](../Poses/Casual/Tests/), [отчёты Like](../Poses/Like/Tests/), [отчёты Seated](../Poses/Seated/Tests/), [отчёты Tablet](../Poses/Tablet/Tests/) и [отчёты Holiday](../Poses/Holiday/Tests/) до исправления.
4. Проверь `git diff --cached --check` и список файлов. Порядок слияния и отправки описан в [AGENTS.md](../AGENTS.md). `make publish` отправляет коммиты в GitHub. Публикация в Telegram в эту команду не входит.
