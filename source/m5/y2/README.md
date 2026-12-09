# Урок 2. Слизень: класс и объект

**Модуль 5 · Tower Defence** — код ученика в конце урока.

[Текст урока](../../../lessons2/m5/y2.md) · [← Урок 1](../y1/) · [Урок 3 →](../y3/) · [Модуль 5](../README.md) · [Все уроки](../../README.md)

## Что нового

- Созданы скрипты `EnemyUnit` и `EnemySpawner`.
- `EnemyUnit`: поля `maxHealth`, `moveSpeed` и `currentHealth`, методы `TakeDamage()` и `Die()`.
- `BoltProjectile`: добавлено поле `damage` и метод `OnTriggerEnter2D()`.
- `EnemySpawner`: поля `enemyPrefab`, `spawnInterval` и `rangeX`, таймер и метод `SpawnEnemy()`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`EnemySpawner.cs`](EnemySpawner.cs) | новый | `Spawner` | Каждые `spawnInterval` секунд создаёт слизня в случайном месте над экраном. |
| [`EnemyUnit.cs`](EnemyUnit.cs) | новый | префаб `Slime` | Слизень идёт вниз к стене и погибает, когда здоровье доходит до нуля. |
| [`BoltProjectile.cs`](BoltProjectile.cs) | изменён | префаб `Bolt` | Стрела при попадании наносит урон слизню и исчезает сама. |
| [`CrossbowAim.cs`](CrossbowAim.cs) | без изменений | `Crossbow` | Арбалет поворачивается носом к курсору мыши каждый кадр. |
| [`CrossbowShooter.cs`](CrossbowShooter.cs) | без изменений | `Crossbow` | Арбалет по таймеру создаёт стрелу в точке выстрела. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M5.Y2` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
