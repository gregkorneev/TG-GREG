# GREG Laugh · Тёмно-синее поло

[Для Telegram](LaughPolo.tgs) · [Плеер](index.html) · [After Effects](LaughPolo.aep) · [Lottie JSON](Design/LaughPolo.json) · [SVG](Design/LaughPolo.svg) · [PNG](Design/LaughPolo.png) · [WebP](Preview/LaughPolo.webp)

![GREG смеётся в синем поло](Preview/LaughPolo.webp)

Второй образ позы «Хохот». GREG держится за живот, зажмуривается и смеётся без слёз. В кадре 106 он переводит дух и открывает глаза. Оба образа используют одну и ту же анимацию, поэтому одежду можно переключать в библиотеке на любом кадре.

## Рисунок и движение

[Модель](Source/build.py) использует мимику и движение рук из Laugh v2. В [polo.py](Source/polo.py) нарисованы тёмно-синее поло с отложным воротником, планка с двумя пуговицами ниже выреза и короткие рукава с узкой окантовкой. Открытые предплечья соединяются с исходными кистями. При повороте запястья контуры частично перекрываются.

[Проверка](Source/check_polo.py) измеряет видимость воротника и пуговиц, контакт рук в локтях и запястьях и отсутствие пересечения рук с лицом на всех 180 кадрах. При сборке в репозитории `make check` дополнительно сверяет контуры лица и ключи движения с Laugh.

## Сборка

В папке сцены или распакованного выпуска выполни с Python 3 и Node.js

~~~sh
python3 -B Source/export.py
~~~

В архиве общие модули Standing, Laugh, Casual и Tablet находятся в `Source/Base`. Для полной проверки нужны py-aep, After Effects с aerender, NumPy, Pillow и модуль render из DurovLab с tlottie и rlottie в PYTHONPATH.

~~~sh
python3 -B Source/export.py --adobe --render --compare
~~~

[Одежда и руки](Tests/LaughPolo.json) · [Bodymovin-TG](Tests/Bodymovin-TG.json) · [Воспроизведение](Tests/playback.json) · [Сверка с After Effects](Tests/AfterEffects.json) · [Контрольные суммы](Tests/SHA256SUMS)

Прозрачный фон, 512 × 512, 60 кадров/с, 3 секунды. Проверки локальные.
