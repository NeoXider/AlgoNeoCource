# Урок 2. Условия else if + составные условия (Dino 3D)

**Модуль 3 · Dino 3D** — код ученика в конце урока.

[Текст урока](../../../lessons2/m3/y2.md) · [← Урок 1](../y1/) · [Урок 3 →](../y3/) · [Модуль 3](../README.md) · [Все уроки](../../README.md)

## Что нового

- Создан `SpeedStateDemo` с полем `speed` и ветвлением `if / else if / else` в `Start()`.
- В `DinoController` добавлены `rayDistance` и `isGrounded`, проверка земли через `Physics.Raycast` и `Debug.DrawRay`.
- В `DinoController` ввод прыжка заменён на `jumpPressed` (`Space` или ЛКМ) и условие `isGrounded && jumpPressed`.
- Создан `CameraController` с полями `target` и `offset`, следование за игроком в `LateUpdate()`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`CameraController.cs`](CameraController.cs) | новый | `Main Camera` | Следует за игроком по оси X в `LateUpdate`, сохраняя высоту и глубину камеры. |
| [`SpeedStateDemo.cs`](SpeedStateDemo.cs) | новый | `Diagnostics` | По значению `speed` выбирает одно из трёх сообщений о скорости в `Start()`. |
| [`DinoController.cs`](DinoController.cs) | изменён | `Player` | Двигает игрока, проверяет землю лучом вниз и прыгает только с земли. |
| [`DinoDiagnostics.cs`](DinoDiagnostics.cs) | без изменений | `Diagnostics` | Создаёт пять значений `bool` сравнениями полей и выводит их в консоль. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M3.Y2` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
