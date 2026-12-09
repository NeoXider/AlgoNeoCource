# Урок 4. Random.Range, бот, временный режим

**Модуль 4 · Крестики-нолики** — код ученика в конце урока.

[Текст урока](../../../lessons2/m4/y4.md) · [← Урок 3](../y3/) · [Урок 5 →](../y5/) · [Модуль 4](../README.md) · [Все уроки](../../README.md)

## Что нового

- Создан `TicTacToeBot` с методами `GetFreeCells`, `GetRandomMove`, `ChooseMove`.
- В `TicTacToeGame` добавлены поля `bot` и `playWithBot`, метод `MakeBotMove`.
- В `HandleCellClicked` добавлен вызов бота после хода игрока.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`TicTacToeBot.cs`](TicTacToeBot.cs) | новый | `GameManager` | Собирает свободные клетки `GetFreeCells` и случайно выбирает ход через `ChooseMove`. |
| [`TicTacToeGame.cs`](TicTacToeGame.cs) | изменён | `GameManager` | Делает ходы игрока и бота: после клика при `playWithBot` вызывает `MakeBotMove`. |
| [`BoardCell.cs`](BoardCell.cs) | без изменений | `Cell0` | Сообщает игре о клике, показывает и очищает символ, включает и отключает кнопку. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M4.Y4` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
