# Урок 3. Стена, экран и правила

**Модуль 5 · Tower Defence** — код ученика в конце урока.

[Текст урока](../../../lessons2/m5/y3.md) · [← Урок 2](../y2/) · [Урок 4 →](../y4/) · [Модуль 5](../README.md) · [Все уроки](../../README.md)

## Что нового

- Созданы скрипты `DefenceUI`, `DefensePoint` и `DefenceController`.
- `DefenceUI`: поля `wallText` и `gameOverPanel`, методы `ShowWallHealth()` и `ShowGameOver()`.
- `DefensePoint`: прочность стены, метод `TakeDamage()` и сообщение контроллеру при нуле прочности.
- `EnemyUnit`: добавлено поле `wallDamage` и удар по стене в `OnTriggerEnter2D()`.
- `DefenceController`: методы `GameOver()` и `Restart()`, перезапуск сцены.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`DefenceController.cs`](DefenceController.cs) | новый | `DefenceController` | При нуле прочности показывает панель проигрыша, останавливает время и перезапускает сцену. |
| [`DefenceUI.cs`](DefenceUI.cs) | новый | `Canvas` | Показывает прочность стены и прячет или показывает панель проигрыша. |
| [`DefensePoint.cs`](DefensePoint.cs) | новый | `DefensePoint` | Стена помнит прочность, принимает удар слизня и сообщает о разрушении контроллеру. |
| [`EnemyUnit.cs`](EnemyUnit.cs) | изменён | префаб `Slime` | Слизень идёт вниз и при касании со стеной бьёт её и исчезает. |
| [`BoltProjectile.cs`](BoltProjectile.cs) | без изменений | префаб `Bolt` | Стрела при попадании наносит урон слизню и исчезает сама. |
| [`CrossbowAim.cs`](CrossbowAim.cs) | без изменений | `Crossbow` | Арбалет поворачивается носом к курсору мыши каждый кадр. |
| [`CrossbowShooter.cs`](CrossbowShooter.cs) | без изменений | `Crossbow` | Арбалет по таймеру создаёт стрелу в точке выстрела. |
| [`EnemySpawner.cs`](EnemySpawner.cs) | без изменений | `Spawner` | Каждые `spawnInterval` секунд создаёт слизня в случайном месте над экраном. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M5.Y3` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
