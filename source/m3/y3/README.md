# Урок 3. Циклы for и while (Dino 3D)

**Модуль 3 · Dino 3D** — код ученика в конце урока.

[Текст урока](../../../lessons2/m3/y3.md) · [← Урок 2](../y2/) · [Урок 4 →](../y4/) · [Модуль 3](../README.md) · [Все уроки](../../README.md)

## Что нового

- Создан `LoopCounterDemo`: цикл `for` в `Start()` выводит пять сообщений о спавне.
- Создан `ObstacleTrigger`: `Destroy(gameObject, 10f)` в `Start()` и `Debug.Log` в `OnTriggerEnter()`.
- Создан `ObstacleSpawner` с полями `obstaclePrefab`, `spawnInterval` и `timer`, создание препятствий в `Update()` через `Instantiate`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`LoopCounterDemo.cs`](LoopCounterDemo.cs) | новый | `Diagnostics` | В `Start()` циклом `for` выводит пять сообщений о спавне препятствия. |
| [`ObstacleSpawner.cs`](ObstacleSpawner.cs) | новый | `Spawner` | По таймеру `timer` создаёт копии префаба препятствия через интервал `spawnInterval`. |
| [`ObstacleTrigger.cs`](ObstacleTrigger.cs) | новый | префаб `Obstacle` | Удаляет препятствие через 10 секунд и сообщает о столкновении в консоль. |
| [`CameraController.cs`](CameraController.cs) | без изменений | `Main Camera` | Следует за игроком по оси X в `LateUpdate`, сохраняя высоту и глубину камеры. |
| [`DinoController.cs`](DinoController.cs) | без изменений | `Player` | Двигает игрока, проверяет землю лучом вниз и прыгает только с земли. |
| [`DinoDiagnostics.cs`](DinoDiagnostics.cs) | без изменений | `Diagnostics` | Создаёт пять значений `bool` сравнениями полей и выводит их в консоль. |
| [`SpeedStateDemo.cs`](SpeedStateDemo.cs) | без изменений | `Diagnostics` | По значению `speed` выбирает одно из трёх сообщений о скорости в `Start()`. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M3.Y3` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
