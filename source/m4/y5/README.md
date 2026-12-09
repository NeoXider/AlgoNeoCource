# Урок 5. Статус, режимы, визуал, сборка

**Модуль 4 · Крестики-нолики** — код ученика в конце урока.

[Текст урока](../../../lessons2/m4/y5.md) · [← Урок 4](../y4/) · [Модуль 4](../README.md) · [Все уроки](../../README.md)

## Что нового

- Создан `TicTacToeUI` с полями `statusText`, `modePanel`, `gamePanel`, `twoPlayersButton`, `botButton`.
- Добавлены `ShowModeSelection`, `ShowGamePanel`, `SetStatusText`, обработчики `OnTwoPlayersClicked` и `OnBotClicked`.
- В `TicTacToeGame` добавлены поле `ui` и методы `StartNewMatch`, `StartTwoPlayersGame`, `StartBotGame`, `UpdateStatusText`; в `Start` остался только `PrepareBoardCells`.
- `FinishGameWithWinner` и `FinishGameWithDraw` показывают итог через `ui.SetStatusText`.

## Скрипты

| Скрипт | В уроке | Где стоит | Что делает |
| --- | --- | --- | --- |
| [`TicTacToeUI.cs`](TicTacToeUI.cs) | новый | `GameManager` | Показывает панели `ShowModeSelection` и `ShowGamePanel`, пишет статус и запускает выбранный режим. |
| [`TicTacToeGame.cs`](TicTacToeGame.cs) | изменён | `GameManager` | Запускает режимы вдвоём и против бота, обновляет статус `UpdateStatusText` и показывает итог. |
| [`BoardCell.cs`](BoardCell.cs) | без изменений | `Cell0` | Сообщает игре о клике, показывает и очищает символ, включает и отключает кнопку. |
| [`TicTacToeBot.cs`](TicTacToeBot.cs) | без изменений | `GameManager` | Собирает свободные клетки `GetFreeCells` и случайно выбирает ход через `ChooseMove`. |

---

В проекте ученика скрипты лежат в `Assets/_source/Scripts`. `namespace Lessons.M4.Y5` есть только здесь, чтобы код всех уроков компилировался в одном проекте; в уроке класс пишется без `namespace`.
