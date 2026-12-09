# Урок 2. Очередь хода и логика клетки

**Модуль 4 · Крестики-нолики** — код ученика в конце урока.

[Текст урока](../../../lessons2/m4/y2.md) · [← Урок 1](../y1/) · [Урок 3 →](../y3/) · [Модуль 4](../README.md) · [Все уроки](../../README.md)

## Что нового

- В `TicTacToeGame` добавлены `oSymbol`, `currentPlayer`, `isGameOver`.
- Добавлены `MakeMove` и `SwitchPlayer`, обновлены `HandleCellClicked` и `UpdateCell`.
- В `BoardCell` добавлен `SetInteractable`, `UpdateCell` отключает занятую клетку.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`BoardCell.cs`](BoardCell.cs) | изменён | `Cell0` | Сообщает игре о клике, показывает символ и отключает занятую кнопку через `SetInteractable`. |
| [`TicTacToeGame.cs`](TicTacToeGame.cs) | изменён | `GameManager` | Чередует `X` и `O` через `currentPlayer`, делает ход `MakeMove` и переключает игрока. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M4.Y2` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
