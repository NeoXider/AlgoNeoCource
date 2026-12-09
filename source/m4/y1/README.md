# Урок 1. Поле, массив, клик

**Модуль 4 · Крестики-нолики** — код ученика в конце урока.

[Текст урока](../../../lessons2/m4/y1.md) · [Урок 2 →](../y2/) · [Модуль 4](../README.md) · [Все уроки](../../README.md)

## Что нового

- Созданы `BoardCell` и `TicTacToeGame`, поля `cellIndex`, `button`, `symbolText`, `game`, `boardCells`, `xSymbol`, `board`.
- Добавлены `Awake`, `OnDestroy`, `Setup`, `SetSymbol`, `OnCellClicked` в `BoardCell`.
- Добавлены `Start`, `PrepareBoardCells`, `HandleCellClicked`, `UpdateCell` в `TicTacToeGame`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`BoardCell.cs`](BoardCell.cs) | новый | `Cell0`, префаб `Cell0` | Сообщает игре `HandleCellClicked(cellIndex)` при клике и показывает символ через `SetSymbol`. |
| [`TicTacToeGame.cs`](TicTacToeGame.cs) | новый | `GameManager` | Хранит поле `board`, готовит клетки `PrepareBoardCells` и по клику ставит `X` в клетку. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M4.Y1` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
