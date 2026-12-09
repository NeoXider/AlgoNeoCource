# Код уроков

Код, который будет у ученика в конце каждого урока курса «C# для Unity» (`course2.json`, папка `lessons2`).

Путь повторяет путь урока: урок `lessons2/m5/y3.md` → код [`source/m5/y3/`](m5/y3/).

| Модуль | Игра | Уроки |
| --- | --- | --- |
| [Модуль 2](m2/) | Кликер | [1](m2/y1/) · [2](m2/y2/) · [3](m2/y3/) · [4](m2/y4/) · [5](m2/y5/) |
| [Модуль 3](m3/) | Dino 3D | [1](m3/y1/) · [2](m3/y2/) · [3](m3/y3/) · [4](m3/y4/) |
| [Модуль 4](m4/) | Крестики-нолики | [1](m4/y1/) · [2](m4/y2/) · [3](m4/y3/) · [4](m4/y4/) · [5](m4/y5/) |
| [Модуль 5](m5/) | Tower Defence | [1](m5/y1/) · [2](m5/y2/) · [3](m5/y3/) · [4](m5/y4/) · [5](m5/y5/) · [6](m5/y6/) |
| [Модуль 6](m6/) | Звёздный патруль | [1](m6/y1/) · [2](m6/y2/) · [3](m6/y3/) · [4](m6/y4/) |

## Все уроки

| Урок | Тема | Новое и изменённое в коде |
| --- | --- | --- |
| [m2/y1](m2/y1/) | Основы синтаксиса C# | `HelloWorld` |
| [m2/y2](m2/y2/) | Переменные и типы данных | `ClickerGame`, `PlayerStatus` |
| [m2/y3](m2/y3/) | Арифметические операции | `ClickerGame` |
| [m2/y4](m2/y4/) | Методы и События | `ClickerGame`, `SpriteChanger` |
| [m2/y5](m2/y5/) | Жизненный цикл Unity + эффекты и звук | `ClickerGame` |
| [m3/y1](m3/y1/) | Условные операторы и логические выражения | `DinoController`, `DinoDiagnostics` |
| [m3/y2](m3/y2/) | Условия else if + составные условия (Dino 3D) | `CameraController`, `DinoController`, `SpeedStateDemo` |
| [m3/y3](m3/y3/) | Циклы for и while (Dino 3D) | `LoopCounterDemo`, `ObstacleSpawner`, `ObstacleTrigger` |
| [m3/y4](m3/y4/) | Доработка Dino 3D: Game Over, Restart, UI | `DinoController`, `GameController`, `GameStateDemo`, `ObstacleSpawner`, `ObstacleTrigger` |
| [m4/y1](m4/y1/) | Поле, массив, клик | `BoardCell`, `TicTacToeGame` |
| [m4/y2](m4/y2/) | Очередь хода и логика клетки | `BoardCell`, `TicTacToeGame` |
| [m4/y3](m4/y3/) | List, foreach, победа и ничья | `BoardCell`, `TicTacToeGame` |
| [m4/y4](m4/y4/) | Random.Range, бот, временный режим | `TicTacToeBot`, `TicTacToeGame` |
| [m4/y5](m4/y5/) | Статус, режимы, визуал, сборка | `TicTacToeGame`, `TicTacToeUI` |
| [m5/y1](m5/y1/) | Арбалет: объект с ролью, состоянием и умениями | `BoltProjectile`, `CrossbowAim`, `CrossbowShooter` |
| [m5/y2](m5/y2/) | Слизень: класс и объект | `BoltProjectile`, `EnemySpawner`, `EnemyUnit` |
| [m5/y3](m5/y3/) | Стена, экран и правила | `DefenceController`, `DefenceUI`, `DefensePoint`, `EnemyUnit` |
| [m5/y4](m5/y4/) | Монеты и магазин | `CrossbowShooter`, `DefenceUI`, `EnemyUnit`, `UpgradeShop`, `Wallet` |
| [m5/y5](m5/y5/) | Новые слизни: наследование | `ArmoredEnemy`, `EnemyUnit`, `SplitterEnemy` |
| [m5/y6](m5/y6/) | Волны, сохранение и билд | `DefenceUI`, `EnemySpawner`, `EnemyUnit`, `UpgradeShop`, `Wallet` |
| [m6/y1](m6/y1/) | Корабль, пули и общий родитель | `MovingObject`, `PlayerMovement`, `Shooter`, `Spawner` |
| [m6/y2](m6/y2/) | Враги: наследование в три этажа | `Bullet`, `Enemy`, `EnemyShip`, `PlayerHealth` |
| [m6/y3](m6/y3/) | Очки, экран и бонусы | `Bonus`, `Enemy`, `PlayerHealth`, `PlayerShooter`, `Shooter`, `ShooterController`, `ShooterUI` |
| [m6/y4](m6/y4/) | Взрывы, звук, фон, рекорд и билд | `Bomb`, `Enemy`, `ScrollingBackground`, `ShooterController`, `ShooterUI`, `Spawner` |

## Как устроено

- В папке урока — полный набор скриптов на конец урока и `README.md`: что нового, где стоит каждый скрипт, что он делает.
- В проекте ученика скрипты лежат в `Assets/_source/Scripts`.
- `namespace Lessons.M5.Y3` и т. п. есть только здесь, чтобы код всех уроков компилировался в одном Unity-проекте. В уроке класс пишется без `namespace`.
- Проверки `contains` в блоках `check` сверяются с этими файлами: `py tools/analyze_lessons.py --root lessons2`.
