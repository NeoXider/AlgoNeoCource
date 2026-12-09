# Модуль 3 · Dino 3D

Игра модуля — раннер в 3D: прыжок, камера, препятствия из префаба, Game Over, счёт и перезапуск.

[Все уроки](../README.md)

| Урок | Тема | Новое и изменённое в коде | Скриптов |
| --- | --- | --- | --- |
| [Урок 1](y1/) | Условные операторы и логические выражения | `DinoController`, `DinoDiagnostics` | 2 |
| [Урок 2](y2/) | Условия else if + составные условия (Dino 3D) | `CameraController`, `DinoController`, `SpeedStateDemo` | 4 |
| [Урок 3](y3/) | Циклы for и while (Dino 3D) | `LoopCounterDemo`, `ObstacleSpawner`, `ObstacleTrigger` | 7 |
| [Урок 4](y4/) | Доработка Dino 3D: Game Over, Restart, UI | `DinoController`, `GameController`, `GameStateDemo`, `ObstacleSpawner`, `ObstacleTrigger` | 9 |

В папке урока лежит полный набор скриптов на конец урока, а не только изменённые. В README урока — что нового и где стоит каждый скрипт.

`namespace Lessons.M3.Y1` … есть только в этих файлах, чтобы все уроки компилировались в одном проекте без конфликта имён. Ученик пишет тот же код без `namespace`.

Проверки `contains` в блоках `check` уроков сверяются с этими файлами:

```text
py tools/analyze_lessons.py --root lessons2 --module m3
```
