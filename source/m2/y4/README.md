# Урок 4. Методы и События

**Модуль 2 · Кликер** — код ученика в конце урока.

[Текст урока](../../../lessons2/m2/y4.md) · [← Урок 3](../y3/) · [Урок 5 →](../y5/) · [Модуль 2](../README.md) · [Все уроки](../../README.md)

## Что нового

- Логика `Update()` в `ClickerGame` разделена на методы `UpdateScore()`, `UpdateScale()` и `UpdateScoreText()`.
- Добавлен метод `UpgradeClickPower(int bonus)`, в `Start()` вызывается `UpgradeClickPower(2)`.
- В `OnPointerDown` запись заменена на `score += clickPower;`.
- Создан скрипт `SpriteChanger` с полями `targetRenderer`, `newSprite` и `triggerButton`.
- В `SpriteChanger` подписка на `onClick` добавлена в `Start()`, снятие подписки — в `OnDestroy()`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`SpriteChanger.cs`](SpriteChanger.cs) | новый | `GameManager` | По нажатию кнопки меняет спрайт объекта на `newSprite`. |
| [`ClickerGame.cs`](ClickerGame.cs) | изменён | `Player` | Каждый кадр обновляет счёт, размер и текст, на клике прибавляет очки. |
| [`HelloWorld.cs`](HelloWorld.cs) | без изменений | `GameManager` | Один раз при запуске выводит `Hello, World!` в консоль. |
| [`PlayerStatus.cs`](PlayerStatus.cs) | без изменений | `Player` | Хранит имя игрока и здоровье в полях `playerName` и `health`. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M2.Y4` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
