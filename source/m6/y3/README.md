# Урок 3. Очки, экран и бонусы

**Модуль 6 · Звёздный патруль** — код ученика в конце урока.

[Текст урока](../../../lessons2/m6/y3.md) · [← Урок 2](../y2/) · [Урок 4 →](../y4/) · [Модуль 6](../README.md) · [Все уроки](../../README.md)

## Что нового

- Созданы `ShooterUI` и `ShooterController` с полями `instance` (синглтон), `score`, `Awake()` и `Start()`.
- В `ShooterController` добавлены `AddScore()`, `GameOver()`, `Restart()` и `using UnityEngine.SceneManagement;`; в `ShooterUI` — `ShowScore()`, `ShowLives()`, `ShowGameOver()`.
- В `Enemy` добавлены `scoreValue`, `bonusPrefab`, `bonusChance`; `Die()` начисляет очки и роняет бонус.
- `PlayerHealth` заменяет `Debug.Log` на `ShowLives()` и зовёт `GameOver()`; `Shooter.Shoot()` стал `protected virtual`, созданы `PlayerShooter` и `Bonus`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`Bonus.cs`](Bonus.cs) | новый | префаб `Bonus` | При касании игрока добавляет пулю в залп и уничтожается. |
| [`PlayerShooter.cs`](PlayerShooter.cs) | новый | `Player` | Выпускает ряд пуль и по бонусу увеличивает их число. |
| [`ShooterController.cs`](ShooterController.cs) | новый | `ShooterController` | Хранит счёт, начисляет очки, завершает и перезапускает игру. |
| [`ShooterUI.cs`](ShooterUI.cs) | новый | `Canvas` | Показывает счёт и жизни, панель проигрыша с итогом. |
| [`Enemy.cs`](Enemy.cs) | изменён | префабы `Asteroid` и `EnemyBullet` | Гибнет от урона, даёт очки и иногда роняет бонус. |
| [`PlayerHealth.cs`](PlayerHealth.cs) | изменён | `Player` | Сообщает экрану жизни, при нуле вызывает проигрыш и уничтожается. |
| [`Shooter.cs`](Shooter.cs) | изменён | префаб `EnemyShip` | По расписанию создаёт одну пулю в точке выстрела. |
| [`Bullet.cs`](Bullet.cs) | без изменений | префаб `Bullet` | При касании врага наносит ему урон и уничтожается. |
| [`EnemyShip.cs`](EnemyShip.cs) | без изменений | префаб `EnemyShip` | Дополняет движение врага качанием влево-вправо по синусу. |
| [`MovingObject.cs`](MovingObject.cs) | без изменений | — | Движет объект по прямой и уничтожает его за краем экрана. |
| [`PlayerMovement.cs`](PlayerMovement.cs) | без изменений | `Player` | Двигает корабль туда, где палец, пока зажата кнопка мыши. |
| [`Spawner.cs`](Spawner.cs) | без изменений | `Spawner` | По расписанию создаёт случайные префабы над верхним краем экрана. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M6.Y3` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
