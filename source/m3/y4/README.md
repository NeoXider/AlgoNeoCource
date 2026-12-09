# Урок 4. Доработка Dino 3D: Game Over, Restart, UI

**Модуль 3 · Dino 3D** — код ученика в конце урока.

[Текст урока](../../../lessons2/m3/y4.md) · [← Урок 3](../y3/) · [Модуль 3](../README.md) · [Все уроки](../../README.md)

## Что нового

- Создан `GameStateDemo` с полем `isGameOver` и проверкой `if / else` в `Start()`.
- Создан `GameController` с полями `isGameOver`, `scoreText`, `gameOverPanel`, `score` и методами `Update()`, `GameOver()`, `Restart()`.
- В `DinoController` добавлено поле `gc`, поиск `GameController` в `Awake()` и проверка `!gc.isGameOver` в `Update()`.
- В `ObstacleSpawner` добавлено поле `gc`, поиск контроллера в `Start()` и проверка `if (!gc.isGameOver)` в `Update()`.
- В `ObstacleTrigger` метод `OnTriggerEnter()` заменён на вызов `gc.GameOver()` вместо `Debug.Log`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`GameController.cs`](GameController.cs) | новый | `GameController` | Считает очки в `Update()`, показывает панель проигрыша и перезапускает сцену в `Restart()`. |
| [`GameStateDemo.cs`](GameStateDemo.cs) | новый | `Diagnostics` | В зависимости от `isGameOver` выводит в консоль одно из двух сообщений. |
| [`DinoController.cs`](DinoController.cs) | изменён | `Player` | Останавливает движение и прыжок после проигрыша, когда `isGameOver` становится `true`. |
| [`ObstacleSpawner.cs`](ObstacleSpawner.cs) | изменён | `Spawner` | По таймеру создаёт препятствия только пока игра не окончена. |
| [`ObstacleTrigger.cs`](ObstacleTrigger.cs) | изменён | префаб `Obstacle` | При столкновении вызывает `GameOver()` и удаляет препятствие через 10 секунд. |
| [`CameraController.cs`](CameraController.cs) | без изменений | `Main Camera` | Следует за игроком по оси X в `LateUpdate`, сохраняя высоту и глубину камеры. |
| [`DinoDiagnostics.cs`](DinoDiagnostics.cs) | без изменений | `Diagnostics` | Создаёт пять значений `bool` сравнениями полей и выводит их в консоль. |
| [`LoopCounterDemo.cs`](LoopCounterDemo.cs) | без изменений | `Diagnostics` | В `Start()` циклом `for` выводит пять сообщений о спавне препятствия. |
| [`SpeedStateDemo.cs`](SpeedStateDemo.cs) | без изменений | `Diagnostics` | По значению `speed` выбирает одно из трёх сообщений о скорости в `Start()`. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M3.Y4` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
