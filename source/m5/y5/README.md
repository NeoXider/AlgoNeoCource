# Урок 5. Новые слизни: наследование

**Модуль 5 · Tower Defence** — код ученика в конце урока.

[Текст урока](../../../lessons2/m5/y5.md) · [← Урок 4](../y4/) · [Урок 6 →](../y6/) · [Модуль 5](../README.md) · [Все уроки](../../README.md)

## Что нового

- Созданы скрипты `ArmoredEnemy` и `SplitterEnemy` — наследники `EnemyUnit`.
- В `EnemyUnit` метод `TakeDamage()` стал `virtual`, а `Die()` стал `protected virtual`.
- `ArmoredEnemy`: поле `armor` и своя версия `TakeDamage()` с уменьшением урона.
- `SplitterEnemy`: поля `smallPrefab` и `pieces`, своя версия `Die()` с распадом на маленьких слизней.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`ArmoredEnemy.cs`](ArmoredEnemy.cs) | новый | префаб `SlimeArmored` | Бронированный слизень уменьшает урон на броню, но хотя бы единица проходит всегда. |
| [`SplitterEnemy.cs`](SplitterEnemy.cs) | новый | префаб `SlimeSplitter` | При гибели распадается на маленьких слизней и вызывает обычную гибель. |
| [`EnemyUnit.cs`](EnemyUnit.cs) | изменён | префаб `Slime` | Слизень идёт вниз, бьёт стену и при гибели отдаёт награду кошельку. |
| [`BoltProjectile.cs`](BoltProjectile.cs) | без изменений | префаб `Bolt` | Стрела при попадании наносит урон слизню и исчезает сама. |
| [`CrossbowAim.cs`](CrossbowAim.cs) | без изменений | `Crossbow` | Арбалет поворачивается носом к курсору мыши каждый кадр. |
| [`CrossbowShooter.cs`](CrossbowShooter.cs) | без изменений | `Crossbow` | Стреляет по таймеру и передаёт каждой стреле свой урон `boltDamage`. |
| [`DefenceController.cs`](DefenceController.cs) | без изменений | `DefenceController` | При нуле прочности показывает панель проигрыша, останавливает время и перезапускает сцену. |
| [`DefenceUI.cs`](DefenceUI.cs) | без изменений | `Canvas` | Показывает прочность стены, монеты и цены на кнопках магазина. |
| [`DefensePoint.cs`](DefensePoint.cs) | без изменений | `DefensePoint` | Стена помнит прочность, принимает удар слизня и сообщает о разрушении контроллеру. |
| [`EnemySpawner.cs`](EnemySpawner.cs) | без изменений | `Spawner` | Каждые `spawnInterval` секунд создаёт слизня в случайном месте над экраном. |
| [`UpgradeShop.cs`](UpgradeShop.cs) | без изменений | `Shop` | За монеты повышает урон и скорость арбалета, цены растут с уровнем. |
| [`Wallet.cs`](Wallet.cs) | без изменений | `Wallet` | Хранит монеты, показывает их на экране и списывает цену покупки. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M5.Y5` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
