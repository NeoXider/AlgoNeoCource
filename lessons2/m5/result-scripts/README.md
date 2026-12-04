# M5 Result Scripts

Папка хранит контрольное состояние C#-скриптов на конец каждого урока модуля 5
(вертикальный Tower Defence, вид сверху).

- `y1` — арбалет: `CrossbowAim` (прицел), `CrossbowShooter` (выстрел по таймеру), `BoltProjectile`.
- `y2` — `EnemyUnit` (закрытое здоровье), попадание стрелы, `EnemySpawner` (один префаб).
- `y3` — `DefensePoint` (стена), `DefenceUI` (экран), `DefenceController` (проигрыш и перезапуск).
- `y4` — `Wallet` (монеты), `UpgradeShop` (два улучшения), урон стрелы от арбалета.
- `y5` — наследники `ArmoredEnemy` и `SplitterEnemy`, массив префабов в спавнере.
- `y6` — финал: волны, сохранение монет и уровней (`PlayerPrefs`), сброс прогресса, эффект гибели.

Правило модуля: один скрипт — одна задача. Стиль кода — как в модулях 2–4:
поля `public`, состояние `private`, таймер `timer += Time.deltaTime`, без `[SerializeField]` и свойств.

У каждого урока свой namespace: `Lessons.M5.Y1` … `Lessons.M5.Y6`.
Так папки можно переносить в Unity для проверки без конфликта одинаковых имён классов.
Ученик пишет тот же код без `namespace`.

Автопроверки уроков (`contains` в блоках `check`) сверяются с этими файлами:

```text
py tools/analyze_lessons.py --root lessons2 --module m5
```

Готовая собранная игра (сцена, префабы, спрайты, звуки) лежит в проекте плагина
`Neo-Cource-Unity`: `Assets/M5`. Спрайты и звуки для учеников — `Assets/M5/Sprites` и `Assets/M5/Audio`.
