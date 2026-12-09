# Урок 1. Арбалет: объект с ролью, состоянием и умениями

**Модуль 5 · Tower Defence** — код ученика в конце урока.

[Текст урока](../../../lessons2/m5/y1.md) · [Урок 2 →](../y2/) · [Модуль 5](../README.md) · [Все уроки](../../README.md)

## Что нового

- Созданы скрипты `CrossbowAim`, `BoltProjectile` и `CrossbowShooter`.
- `CrossbowAim` поворачивает арбалет к курсору мыши в `Update()`.
- `BoltProjectile`: поля `speed` и `lifeTime`, полёт вперёд и самоуничтожение через `Destroy(gameObject, lifeTime)`.
- `CrossbowShooter`: поля `boltPrefab`, `shootPoint` и `shootInterval`, таймер и метод `Shoot()`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`BoltProjectile.cs`](BoltProjectile.cs) | новый | префаб `Bolt` | Стрела летит туда, куда смотрит её нос, и сама исчезает через `lifeTime` секунд. |
| [`CrossbowAim.cs`](CrossbowAim.cs) | новый | `Crossbow` | Арбалет поворачивается носом к курсору мыши каждый кадр. |
| [`CrossbowShooter.cs`](CrossbowShooter.cs) | новый | `Crossbow` | Арбалет по таймеру создаёт стрелу в точке выстрела. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M5.Y1` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
