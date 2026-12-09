# Урок 4. Взрывы, звук, фон, рекорд и билд

**Модуль 6 · Звёздный патруль** — код ученика в конце урока.

[Текст урока](../../../lessons2/m6/y4.md) · [← Урок 3](../y3/) · [Модуль 6](../README.md) · [Все уроки](../../README.md)

## Что нового

- В `Enemy` добавлено поле `explosionPrefab`, в `Die()` — создание взрыва при гибели.
- Создан `ScrollingBackground` с полями `speed`, `loopHeight` и зацикливанием в `Update()`.
- В `Spawner` добавлены `minInterval`, `interval`, `intervalStep`; `InvokeRepeating` заменён на `Invoke(nameof(Spawn), interval)`, пауза сокращается в `Spawn()`.
- Создан `Bomb` с `damage` = `100`; `ShooterUI.ShowGameOver()` принимает рекорд, `ShooterController.GameOver()` хранит рекорд в `PlayerPrefs`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`Bomb.cs`](Bomb.cs) | новый | префаб `Bomb` | При касании игрока наносит всем врагам урон и уничтожается. |
| [`ScrollingBackground.cs`](ScrollingBackground.cs) | новый | `Background` | Двигает фон вниз и возвращает наверх, зацикливая картинки. |
| [`Enemy.cs`](Enemy.cs) | изменён | префабы `Asteroid` и `EnemyBullet` | Гибнет от урона, даёт очки, роняет бонус и создаёт взрыв. |
| [`ShooterController.cs`](ShooterController.cs) | изменён | `ShooterController` | Хранит счёт и рекорд, при проигрыше записывает новый рекорд. |
| [`ShooterUI.cs`](ShooterUI.cs) | изменён | `Canvas` | Показывает счёт и жизни, панель проигрыша с итогом и рекордом. |
| [`Spawner.cs`](Spawner.cs) | изменён | `Spawner` | Создаёт врагов с постепенно сокращающейся паузой до предела. |
| [`Bonus.cs`](Bonus.cs) | без изменений | префаб `Bonus` | При касании игрока добавляет пулю в залп и уничтожается. |
| [`Bullet.cs`](Bullet.cs) | без изменений | префаб `Bullet` | При касании врага наносит ему урон и уничтожается. |
| [`EnemyShip.cs`](EnemyShip.cs) | без изменений | префаб `EnemyShip` | Дополняет движение врага качанием влево-вправо по синусу. |
| [`MovingObject.cs`](MovingObject.cs) | без изменений | — | Движет объект по прямой и уничтожает его за краем экрана. |
| [`PlayerHealth.cs`](PlayerHealth.cs) | без изменений | `Player` | Сообщает экрану жизни, при нуле вызывает проигрыш и уничтожается. |
| [`PlayerMovement.cs`](PlayerMovement.cs) | без изменений | `Player` | Двигает корабль туда, где палец, пока зажата кнопка мыши. |
| [`PlayerShooter.cs`](PlayerShooter.cs) | без изменений | `Player` | Выпускает ряд пуль и по бонусу увеличивает их число. |
| [`Shooter.cs`](Shooter.cs) | без изменений | префаб `EnemyShip` | По расписанию создаёт одну пулю в точке выстрела. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M6.Y4` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
