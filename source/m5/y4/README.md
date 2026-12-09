# Урок 4. Монеты и магазин

**Модуль 5 · Tower Defence** — код ученика в конце урока.

[Текст урока](../../../lessons2/m5/y4.md) · [← Урок 3](../y3/) · [Урок 5 →](../y5/) · [Модуль 5](../README.md) · [Все уроки](../../README.md)

## Что нового

- Созданы скрипты `Wallet` и `UpgradeShop`.
- `DefenceUI`: поля `coinsText`, `damagePriceText` и `speedPriceText`, методы `ShowCoins()` и `ShowPrices()`.
- `Wallet`: методы `AddCoins()`, `TrySpend()` и `UpdateCoins()`.
- `EnemyUnit`: поле `reward` и награда кошельку в `Die()`; `CrossbowShooter`: поле `boltDamage` и передача урона стреле в `Shoot()`.
- `UpgradeShop`: уровни `damageLevel` и `speedLevel`, расчёт цены и покупки `BuyDamage()` и `BuySpeed()`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`UpgradeShop.cs`](UpgradeShop.cs) | новый | `Shop` | За монеты повышает урон и скорость арбалета, цены растут с уровнем. |
| [`Wallet.cs`](Wallet.cs) | новый | `Wallet` | Хранит монеты, показывает их на экране и списывает цену покупки. |
| [`CrossbowShooter.cs`](CrossbowShooter.cs) | изменён | `Crossbow` | Стреляет по таймеру и передаёт каждой стреле свой урон `boltDamage`. |
| [`DefenceUI.cs`](DefenceUI.cs) | изменён | `Canvas` | Показывает прочность стены, монеты и цены на кнопках магазина. |
| [`EnemyUnit.cs`](EnemyUnit.cs) | изменён | префаб `Slime` | Слизень идёт вниз, бьёт стену и при гибели отдаёт награду кошельку. |
| [`BoltProjectile.cs`](BoltProjectile.cs) | без изменений | префаб `Bolt` | Стрела при попадании наносит урон слизню и исчезает сама. |
| [`CrossbowAim.cs`](CrossbowAim.cs) | без изменений | `Crossbow` | Арбалет поворачивается носом к курсору мыши каждый кадр. |
| [`DefenceController.cs`](DefenceController.cs) | без изменений | `DefenceController` | При нуле прочности показывает панель проигрыша, останавливает время и перезапускает сцену. |
| [`DefensePoint.cs`](DefensePoint.cs) | без изменений | `DefensePoint` | Стена помнит прочность, принимает удар слизня и сообщает о разрушении контроллеру. |
| [`EnemySpawner.cs`](EnemySpawner.cs) | без изменений | `Spawner` | Каждые `spawnInterval` секунд создаёт слизня в случайном месте над экраном. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M5.Y4` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
