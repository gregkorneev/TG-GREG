# TG-GREG

[Вики проекта](wiki/README.md) · [Каталог файлов](wiki/catalog.md) · [Инструкции для агентов](AGENTS.md)

Один персонаж и семь зацикленных анимаций с прозрачным фоном. Каждая рассчитана на 3 секунды при 60 кадрах/с. Размер холста TGS составляет 512 × 512 пикселей.

| GREG Heart · Сердце над ладонью |
| :---: |
| ![Красный платок превращается в сердце](Heart/Preview/Heart.webp) |
| [TGS](Heart/Heart.tgs) · [After Effects](Heart/Heart.aep) · [SVG](Heart/Design/Heart.svg) · [Плеер](Heart/index.html) |
| [Скачать комплект ZIP](releases/Heart-v1.zip) · [Слои и сборка](Heart/README.md) |

| Стоя в бордовом джемпере | За iPad Air |
| :---: | :---: |
| ![Стоит в джемпере и подмигивает](Casual/Preview/Burgundy.webp) | ![Делает заметки с помощью Apple Pencil](Tablet/Preview/iPadAir.webp) |
| [TGS](Casual/Burgundy.tgs) · [After Effects](Casual/Casual.aep) · [SVG](Casual/Design/Burgundy.svg) · [Плеер](Casual/index.html) | [TGS](Tablet/iPadAir.tgs) · [After Effects](Tablet/Tablet.aep) · [SVG](Tablet/Design/iPadAir.svg) · [Плеер](Tablet/index.html) |
| [Скачать комплект ZIP](releases/Casual-v1.zip) · [Слои и сборка](Casual/README.md) | [Скачать комплект ZIP](releases/Tablet-v1.zip) · [Слои и сборка](Tablet/README.md) |

| Стоя с лайком | С хлопушкой |
| :---: | :---: |
| ![Показывает большой палец](Like/Preview/ThumbsUp.webp) | ![Открывает хлопушку](Holiday/Preview/Santa.webp) |
| [TGS](Like/ThumbsUp.tgs) · [After Effects](Like/Like.aep) · [SVG](Like/Design/ThumbsUp.svg) | [TGS](Holiday/Santa.tgs) · [After Effects](Holiday/Holiday.aep) · [SVG](Holiday/Design/Santa.svg) |
| [Скачать комплект ZIP](releases/Like-v1.zip) | [Скачать комплект ZIP](releases/Holiday-v2.zip) |
| [Слои и сборка](Like/README.md) · [Персонаж](image2.PNG) | [Слои и сборка](Holiday/README.md) · [Персонаж](image2.PNG) |

| За ноутбуком | Стоя |
| :---: | :---: |
| ![Печатает и подмигивает](Seated/Preview/Laptop.webp) | ![Поворачивается и подмигивает](Standing/Preview/Navy.webp) |
| [TGS](Seated/Laptop.tgs) · [After Effects](Seated/Seated.aep) · [SVG](Seated/Design/Laptop.svg) | [TGS](Standing/Navy.tgs) · [After Effects](Standing/Standing.aep) · [SVG](Standing/Design/Navy.svg) |
| [Скачать комплект ZIP](releases/Seated-v1.zip) | [Скачать комплект ZIP](releases/Standing-v1.zip) |
| [Слои и сборка](Seated/README.md) · [Референс](image3.PNG) | [Слои и сборка](Standing/README.md) · [Референс](image2.PNG) |

## Просмотр и редактирование

Откройте локальный плеер для [Heart](Heart/index.html), [позы в джемпере](Casual/index.html), [iPad Air](Tablet/index.html), [лайка](Like/index.html), [новогодней сцены](Holiday/index.html), [позы за ноутбуком](Seated/index.html) или [позы стоя](Standing/index.html). Плеер работает без сети. Пробел ставит анимацию на паузу, стрелки позволяют переходить между кадрами. В After Effects композиции называются **Heart**, **Burgundy**, **iPadAir**, **ThumbsUp**, **Santa**, **Laptop** и **Navy** соответственно.

В каждой папке `Design` лежат Lottie JSON, SVG и PNG. Каталоги `Tests` содержат отчёты и контрольные кадры. [Общие исходники](Standing/Source) задают форму лица, одежду, палитру и экспорт. [Heart](Heart/Source) добавляет движение правой руки и превращение нагрудного платка в сердце. [Поза в джемпере](Casual/Source) сохраняет поворот головы и подмигивание из Standing. Свободная рука слегка покачивается при повороте. [Сцена за iPad Air](Tablet/Source) использует анфас исходной модели и добавляет работу стилусом. [Версия с лайком](Like/Source) добавляет движение руки и пальцев к стоячей позе. [Код сидячей позы](Seated/Source) добавляет кресло, компьютер и движения рук и ног. [Новогодняя сцена](Holiday/Source) использует то же лицо и добавляет шубу, колпак, бородку и хлопушку с конфетти.

## Проверка

Из корня репозитория запустите `make check`. В эту команду входит `make check-wiki`, которая проверяет каталог и ссылки. После изменений в моделях обновляйте каталог через `make wiki`. Для проверки анимаций нужны Python 3.9 или новее, Node.js 22 и Make. Проверка сверяет контрольные суммы всех семи версий и архивов, затем во временных папках заново собирает JSON, TGS, SVG и плееры. Она сравнивает их с сохранёнными файлами побайтово.

Для полной проверки в After Effects и двух движках Lottie следуйте инструкциям в папке нужной позы. Браузерный тест запускается из `Heart`, `Casual`, `Tablet`, `Like`, `Holiday`, `Seated` или `Standing` командой `node ../work/qa.cjs` с установленным Playwright и Chromium.

Полная локальная коллекция [DurovLab](DurovLab/README.md) содержит сторонние работы. В Git сохранены отчёт, исходники инструментов, таблицы, собственные эксперименты, лицензии и [манифест источников](DurovLab/sources/telegram_manifest.json). Архивы конкурса, оригинальные чужие анимации и локальный кеш остаются на компьютере. Для запуска и сборки стикеров они не нужны.
