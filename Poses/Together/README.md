# GREG и Ксения · Украшаем ёлку

[TGS](Together.tgs) · [Плеер](index.html) · [After Effects](Together.aep) · [Lottie JSON](Design/Together.json) · [SVG](Design/Together.svg) · [PNG](Design/Together.png) · [Анимация WebP](Preview/Together.webp)

Грег и Ксения держат одну звезду и вместе ставят её на ёлку. Ксения машет рукой, Грег подмигивает. Гирлянда загорается от макушки до нижних ветвей.

![Грег и Ксения украшают ёлку](Preview/Together.webp)

| Кадры | Движение |
| --- | --- |
| 0–33 | Оба приподнимают звезду. Ксения переносит вес на опорную ногу и сгибает другую. |
| 34–66 | Звезда опускается на макушку и слегка пружинит. |
| 62–80 | Включаются верхний, средний и нижний ряды лампочек. |
| 86–132 | Грег и Ксения отпускают звезду. Обе руки видны по сторонам ёлки. |
| 133–179 | Они снова берут звезду и возвращаются к первому кадру. |

## Сборка

Из этой папки выполни `python3 -B Source/export.py`. Для сборки TGS нужен Node.js 22. При работе из архива оставь вложенную папку `Source/Base` рядом с исходниками. В ней лежат общие модули, рисунки Tree и KseniaWave, плеер и упаковщик.

- [build.py](Source/build.py) собирает персонажей в полный рост и управляет гирляндой.
- [gesture.py](Source/gesture.py) задаёт траекторию звезды и положение локтей. Кисти следуют за звездой до момента отпускания.
- [winterwear.py](Source/winterwear.py) рисует юбку, ноги, сапожки, остролист и снежинки. В этой сцене у Грега приподнят колпак и открытый подбородок.
- [check_together.py](Source/check_together.py) измеряет пересечение силуэтов по всем кадрам готового TGS.

Для обновления AEP, превью и отчётов добавь `--adobe --render --compare`. Нужны py-aep, Pillow, NumPy, модуль render с библиотеками tlottie и rlottie и After Effects.

[Контакт рук и звезды](Tests/Together.json) · [Воспроизведение](Tests/playback.json) · [After Effects](Tests/AfterEffects.json) · [Bodymovin-TG](Tests/Bodymovin-TG.json) · [Контрольные суммы](Tests/SHA256SUMS)
