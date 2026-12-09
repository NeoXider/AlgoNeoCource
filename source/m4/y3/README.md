# Урок 3. List, foreach, победа и ничья

**Модуль 4 · Крестики-нолики** — код ученика в конце урока.

[Текст урока](../../../lessons2/m4/y3.md) · [← Урок 2](../y2/) · [Урок 4 →](../y4/) · [Модуль 4](../README.md) · [Все уроки](../../README.md)

## Что нового

- `boardCells` заменён с массива на `List<BoardCell>`, в `PrepareBoardCells` используется `Count`.
- В `BoardCell` добавлен `ClearCell`; в `TicTacToeGame` добавлены `ResetBoard` и `SetBoardInteractable`.
- Добавлены `IsCellIndexValid`, `MatchesLine`, `CheckWinner`, `IsBoardFull`, `FinishGameWithWinner`, `FinishGameWithDraw`, обновлён `MakeMove`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`BoardCell.cs`](BoardCell.cs) | изменён | `Cell0` | Сообщает игре о клике, показывает и очищает символ, включает и отключает кнопку. |
| [`TicTacToeGame.cs`](TicTacToeGame.cs) | изменён | `GameManager` | Проверяет победу `CheckWinner` и ничью `IsBoardFull`, завершает партию и сбрасывает поле. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M4.Y3` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
