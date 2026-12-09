# Модуль 5 · Tower Defence

Игра модуля — вертикальный Tower Defence под телефон: арбалет, слизни, стена, монеты, магазин, волны и сохранение.

[Все уроки](../README.md)

| Урок | Тема | Новое и изменённое в коде | Скриптов |
| --- | --- | --- | --- |
| [Урок 1](y1/) | Арбалет: объект с ролью, состоянием и умениями | `BoltProjectile`, `CrossbowAim`, `CrossbowShooter` | 3 |
| [Урок 2](y2/) | Слизень: класс и объект | `BoltProjectile`, `EnemySpawner`, `EnemyUnit` | 5 |
| [Урок 3](y3/) | Стена, экран и правила | `DefenceController`, `DefenceUI`, `DefensePoint`, `EnemyUnit` | 8 |
| [Урок 4](y4/) | Монеты и магазин | `CrossbowShooter`, `DefenceUI`, `EnemyUnit`, `UpgradeShop`, `Wallet` | 10 |
| [Урок 5](y5/) | Новые слизни: наследование | `ArmoredEnemy`, `EnemyUnit`, `SplitterEnemy` | 12 |
| [Урок 6](y6/) | Волны, сохранение и билд | `DefenceUI`, `EnemySpawner`, `EnemyUnit`, `UpgradeShop`, `Wallet` | 12 |

В папке урока лежит полный набор скриптов на конец урока, а не только изменённые. В README урока — что нового и где стоит каждый скрипт.

Правило модуля: один скрипт — одна задача. Стиль кода — как в модулях 2–4: поля `public`, состояние `private`, таймер `timer += Time.deltaTime`, без `[SerializeField]` и свойств.

`namespace Lessons.M5.Y1` … есть только в этих файлах, чтобы все уроки компилировались в одном проекте без конфликта имён. Ученик пишет тот же код без `namespace`.

Проверки `contains` в блоках `check` уроков сверяются с этими файлами:

```text
py tools/analyze_lessons.py --root lessons2 --module m5
```

Готовая собранная игра (сцена, префабы, спрайты, звуки) — в проекте плагина `Neo-Cource-Unity`: `Assets/M5`.
