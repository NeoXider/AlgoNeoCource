# Урок 3. Арифметические операции

**Модуль 2 · Кликер** — код ученика в конце урока.

[Текст урока](../../../lessons2/m2/y3.md) · [← Урок 2](../y2/) · [Урок 4 →](../y4/) · [Модуль 2](../README.md) · [Все уроки](../../README.md)

## Что нового

- В `ClickerGame` добавлен интерфейс `IPointerDownHandler` и метод `OnPointerDown(PointerEventData eventData)`.
- В `OnPointerDown` счёт увеличен на `clickPower`, добавлен вывод счёта в консоль.
- Добавлен метод `Update()`: счёт уменьшается через `Time.deltaTime`, размер меняется через `transform.localScale`.
- Добавлено поле `textScore` типа `TMP_Text`, в `Update()` обновляется `textScore.text`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`ClickerGame.cs`](ClickerGame.cs) | изменён | `Player` | При клике прибавляет очки, каждый кадр уменьшает счёт и обновляет размер и текст. |
| [`HelloWorld.cs`](HelloWorld.cs) | без изменений | `GameManager` | Один раз при запуске выводит `Hello, World!` в консоль. |
| [`PlayerStatus.cs`](PlayerStatus.cs) | без изменений | `Player` | Хранит имя игрока и здоровье в полях `playerName` и `health`. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M2.Y3` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
