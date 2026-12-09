# Урок 5. Жизненный цикл Unity + эффекты и звук

**Модуль 2 · Кликер** — код ученика в конце урока.

[Текст урока](../../../lessons2/m2/y5.md) · [← Урок 4](../y4/) · [Модуль 2](../README.md) · [Все уроки](../../README.md)

## Что нового

- В `ClickerGame` добавлены поля `clickAudioSource`, `clickClip` и `clickFxPrefab`.
- Добавлен метод `Awake()` с поиском `AudioSource` через `GetComponent<AudioSource>()`.
- Добавлен метод `PlayClickFeedback()` со звуком через `PlayOneShot` и эффектом через `Instantiate`.
- Вызов `PlayClickFeedback()` добавлен в `OnPointerDown`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`ClickerGame.cs`](ClickerGame.cs) | изменён | `Player` | На клике прибавляет очки, проигрывает звук и показывает эффект частиц. |
| [`HelloWorld.cs`](HelloWorld.cs) | без изменений | `GameManager` | Один раз при запуске выводит `Hello, World!` в консоль. |
| [`PlayerStatus.cs`](PlayerStatus.cs) | без изменений | `Player` | Хранит имя игрока и здоровье в полях `playerName` и `health`. |
| [`SpriteChanger.cs`](SpriteChanger.cs) | без изменений | `GameManager` | По нажатию кнопки меняет спрайт объекта на `newSprite`. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M2.Y5` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
