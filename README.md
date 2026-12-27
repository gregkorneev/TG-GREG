# TG-GREG

Один персонаж в тёмно-синем костюме и две зацикленные анимации. Обе работают на прозрачном фоне в формате TGS, 512 × 512 пикселей, 60 кадров/с и 3 секунды.

| За ноутбуком | Стоя |
| :---: | :---: |
| ![Печатает и подмигивает](Seated/Preview/Laptop.webp) | ![Поворачивается и подмигивает](Standing/Preview/Navy.webp) |
| [TGS](Seated/Laptop.tgs) · [After Effects](Seated/Seated.aep) · [SVG](Seated/Design/Laptop.svg) | [TGS](Standing/Navy.tgs) · [After Effects](Standing/Standing.aep) · [SVG](Standing/Design/Navy.svg) |
| [Скачать комплект ZIP](releases/Seated-v1.zip) | [Скачать комплект ZIP](releases/Standing-v1.zip) |
| [Слои и сборка](Seated/README.md) · [Референс](image3.PNG) | [Слои и сборка](Standing/README.md) · [Референс](image2.PNG) |

## Просмотр и редактирование

Локально откройте [Seated/index.html](Seated/index.html) или [Standing/index.html](Standing/index.html). Плеер работает без сети. Пробел ставит анимацию на паузу, стрелки позволяют переходить между кадрами. В After Effects композиции называются **Laptop** и **Navy** соответственно.

В каждой папке `Design` лежат Lottie JSON, SVG и PNG. Каталоги `Tests` содержат отчёты и контрольные кадры. [Общие исходники](Standing/Source) задают форму лица, одежду, палитру и экспорт. [Код сидячей позы](Seated/Source) добавляет кресло, компьютер и движения рук и ног.

## Проверка

Из корня репозитория запустите `make check`. Нужны Python 3.9 или новее, Node.js 22 и Make. Проверка сверяет контрольные суммы обеих версий и архивов, затем во временных папках заново собирает JSON, TGS, SVG и плееры. Она сравнивает их с сохранёнными файлами побайтово.

Для полной проверки в After Effects и двух движках Lottie следуйте инструкциям в папке нужной позы. Браузерный тест запускается из `Seated` или `Standing` командой `node ../work/qa.cjs` с установленным Playwright и Chromium.

Полная локальная коллекция [DurovLab](DurovLab/README.md) содержит сторонние работы. В Git сохранены отчёт, исходники инструментов, таблицы, собственные эксперименты, лицензии и [манифест источников](DurovLab/sources/telegram_manifest.json). Архивы конкурса, оригинальные чужие анимации и локальный кеш остаются на компьютере. Для запуска и сборки двух TGS они не нужны.
