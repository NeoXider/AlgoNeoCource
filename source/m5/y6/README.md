# Урок 6. Волны, сохранение и билд

**Модуль 5 · Tower Defence** — код ученика в конце урока.

[Текст урока](../../../lessons2/m5/y6.md) · [← Урок 5](../y5/) · [Модуль 5](../README.md) · [Все уроки](../../README.md)

## Что нового

- `EnemySpawner`: массив `enemyPrefabs` вместо одного префаба, настройки волны `waveSize`, `waveGrowth` и `wavePause`.
- `DefenceUI`: поле `waveText` и метод `ShowWave()`.
- `Wallet`: сохранение монет в `PlayerPrefs` и метод `ResetSave()`.
- `UpgradeShop`: сохранение уровней в `PlayerPrefs` и метод `ResetSave()`.
- `EnemyUnit`: поле `deathEffectPrefab`, брызги при гибели в `Die()`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`DefenceUI.cs`](DefenceUI.cs) | изменён | `Canvas` | Показывает прочность стены, монеты, цены магазина и номер волны. |
| [`EnemySpawner.cs`](EnemySpawner.cs) | изменён | `Spawner` | Выпускает слизней волнами, открывает новые виды и показывает номер волны. |
| [`EnemyUnit.cs`](EnemyUnit.cs) | изменён | префаб `Slime` | Слизень идёт вниз, бьёт стену, при гибели отдаёт награду и оставляет брызги. |
| [`UpgradeShop.cs`](UpgradeShop.cs) | изменён | `Shop` | Хранит уровни улучшений, пересчитывает силу арбалета и цены после покупки. |
| [`Wallet.cs`](Wallet.cs) | изменён | `Wallet` | Загружает и сохраняет монеты в `PlayerPrefs`, показывает их на экране. |
| [`ArmoredEnemy.cs`](ArmoredEnemy.cs) | без изменений | префаб `SlimeArmored` | Бронированный слизень уменьшает урон на броню, но хотя бы единица проходит всегда. |
| [`BoltProjectile.cs`](BoltProjectile.cs) | без изменений | префаб `Bolt` | Стрела при попадании наносит урон слизню и исчезает сама. |
| [`CrossbowAim.cs`](CrossbowAim.cs) | без изменений | `Crossbow` | Арбалет поворачивается носом к курсору мыши каждый кадр. |
| [`CrossbowShooter.cs`](CrossbowShooter.cs) | без изменений | `Crossbow` | Стреляет по таймеру и передаёт каждой стреле свой урон `boltDamage`. |
| [`DefenceController.cs`](DefenceController.cs) | без изменений | `DefenceController` | При нуле прочности показывает панель проигрыша, останавливает время и перезапускает сцену. |
| [`DefensePoint.cs`](DefensePoint.cs) | без изменений | `DefensePoint` | Стена помнит прочность, принимает удар слизня и сообщает о разрушении контроллеру. |
| [`SplitterEnemy.cs`](SplitterEnemy.cs) | без изменений | префаб `SlimeSplitter` | При гибели распадается на маленьких слизней и вызывает обычную гибель. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M5.Y6` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
