# Урок 1. Условные операторы и логические выражения

**Модуль 3 · Dino 3D** — код ученика в конце урока.

[Текст урока](../../../lessons2/m3/y1.md) · [Урок 2 →](../y2/) · [Модуль 3](../README.md) · [Все уроки](../../README.md)

## Что нового

- Создан `DinoDiagnostics` с полями `coins`, `needCoins`, `speed`, `minSpeed`, `skinName`, `bannedName` и `Start()` с пятью сравнениями `bool`.
- Создан `DinoController` с полями `speed` и `jumpForce`, полем `rb` и методами `Awake()`, `Update()`, `Jump()`.
- В `Update()` добавлено движение на `Time.deltaTime` и прыжок по `Input.GetKeyDown(KeyCode.Space)`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`DinoController.cs`](DinoController.cs) | новый | `Player` | Двигает игрока вправо и прыгает по `Space`, задавая скорость `Rigidbody` вверх. |
| [`DinoDiagnostics.cs`](DinoDiagnostics.cs) | новый | `Diagnostics` | Создаёт пять значений `bool` сравнениями полей и выводит их в консоль. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M3.Y1` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
