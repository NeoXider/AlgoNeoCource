# Урок 2. Переменные и типы данных

**Модуль 2 · Кликер** — код ученика в конце урока.

[Текст урока](../../../lessons2/m2/y2.md) · [← Урок 1](../y1/) · [Урок 3 →](../y3/) · [Модуль 2](../README.md) · [Все уроки](../../README.md)

## Что нового

- Создан скрипт `PlayerStatus` с полями `playerName` и `health`.
- Создан скрипт `ClickerGame` с полями `score`, `clickPower` и `penaltyAmount`.
- В `Start()` у `ClickerGame` добавлены сообщения `Debug.Log` для всех переменных.
- Скрипты `PlayerStatus` и `ClickerGame` установлены на объект `Player`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`ClickerGame.cs`](ClickerGame.cs) | новый | `Player` | В `Start()` выводит начальные значения полей кликера в консоль. |
| [`PlayerStatus.cs`](PlayerStatus.cs) | новый | `Player` | Хранит имя игрока и здоровье в полях `playerName` и `health`. |
| [`HelloWorld.cs`](HelloWorld.cs) | без изменений | `GameManager` | Один раз при запуске выводит `Hello, World!` в консоль. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M2.Y2` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
