# M6 Result Scripts

Папка хранит контрольное состояние C#-скриптов на конец каждого урока модуля 6
(вертикальный шутер под телефон «Звёздный патруль»).

- `y1` — `PlayerMovement` (палец / зажатая мышь, без границ экрана), `MovingObject` (общий родитель),
  `Shooter` (автоогонь), `Spawner`.
- `y2` — `Enemy`, `Bullet`, `EnemyShip` (манёвр), `PlayerHealth`; тот же `Shooter` стоит на вражеском корабле.
- `y3` — `ShooterUI` и `ShooterController` — синглтоны: `public static instance` и запись `instance = this` в `Awake()`; `Enemy` и `PlayerHealth` обращаются к ним без поиска по сцене и полей ссылок. `Bonus`, `PlayerShooter : Shooter` (залп из нескольких пуль).
- `y4` — финал: взрывы, `Bomb` (урон всем врагам при подборе), рекорд (`PlayerPrefs`), рост сложности, `ScrollingBackground`.

Правило модуля: один скрипт — одна задача. Стиль кода — как в модулях 2–4:
поля `public`, состояние `private`, без `[SerializeField]` и свойств. Повторы по времени — через `InvokeRepeating` (стрельба, спавн) и `Invoke` (разгон спавна в уроке 4).

У каждого урока свой namespace: `Lessons.M6.Y1` … `Lessons.M6.Y4`.
Так папки можно переносить в Unity для проверки без конфликта одинаковых имён классов.
Ученик пишет тот же код без `namespace`.

Автопроверки уроков (`contains` в блоках `check`) сверяются с этими файлами:

```text
py tools/analyze_lessons.py --root lessons2 --module m6
```

Готовая собранная игра (сцена, префабы, спрайты, звуки) лежит в проекте плагина
`Neo-Cource-Unity`: `Assets/M6`. Спрайты и звуки для учеников — `Assets/M6/Sprites` и `Assets/M6/Audio`.
