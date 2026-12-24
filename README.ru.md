# ui-design-references

Скилл для ИИ-агентов, который помогает проектировать интерфейсы, опираясь на реальные приложения. Работает с Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Cline, Windsurf / Devin и любым другим агентом, который понимает формат скиллов `SKILL.md`.

[English version](README.md)

> **Скилл не самописный.** Это сборка из трёх открытых проектов плюс небольшой скрипт поиска и рабочий процесс, написанные для этого репозитория:
>
> - **Open UI** ([21ar/open-ui](https://github.com/21ar/open-ui)) — 2 978 референсов взаимодействий из 753 приложений, лежат в `data/`.
> - **frontend-design** (Anthropic, [anthropics/skills](https://github.com/anthropics/skills)) — гайд по дизайн-направлению в `references/frontend-design.md`.
> - **modern-web-guidance** ([GoogleChrome/modern-web-guidance-src](https://github.com/GoogleChrome/modern-web-guidance-src), Apache-2.0) — 214 гайдов по веб-платформе в `references/modern-web-guidance/`.
>
> У Open UI и frontend-design лицензия в исходных репозиториях не указана; материалы включены как есть, с указанием авторов, все права остаются за ними. Подробности и порядок запроса на удаление — в [NOTICE.md](NOTICE.md).

## Что делает

Когда задача касается любого интерфейса, агент сам подгружает этот скилл и проходит короткий процесс:

1. **Направление** — выбрать точку зрения: палитру, типографику, компоновку, тексты и проверить себя на типовые клише (`references/frontend-design.md`).
2. **Референсы** — найти в локальном корпусе Open UI реальные приложения, решающие ту же задачу (свайп-селекторы, нижние шторки, командные палитры, онбординг, оформление заказа, …), и прочитать их поведение, таймлайн анимации, замеренные цвета и чек-лист реализации.
3. **Свидетельства** — при желании скачать постер-кадры референса и посмотреть их.
4. **Рабочий интерфейс** — превратить референс в решения по состоянию, компоновке, движению, визуальному стилю, доступности и устойчивости к сбоям.
5. **Реализация** — применить современные практики HTML/CSS/JS из встроенного корпуса на 214 тем (диалоги, поповеры, anchor positioning, view transitions, container queries, scroll-driven анимации, формы, доступность, производительность, …).
6. **Критика и проверка** — отрендерить, снять скриншоты, проверить узкую и широкую ширину, клавиатуру, reduced motion, прерванный ввод и отчитаться, какие референсы использованы.

Всё работает офлайн: корпус лежит в репозитории. Сеть нужна только для скачивания постер-кадров (`media`) и обновления корпуса (`update`).

## Требования

- **Python 3** (только стандартная библиотека) — для скрипта и установщика.
- **git** и доступ в сеть — только для `openui.py update`.
- **Node.js / npx** — необязательно, только для CLI поиска `modern-web-guidance`; те же гайды лежат локально.

## Установка

### Быстрый старт

```sh
git clone https://github.com/Perdokrull/ui-design-references.git
cd ui-design-references
python install.py
```

Без аргументов установщик ищет в домашнем каталоге папки настроек известных агентов и ставит скилл в каждую найденную. Если ничего не найдено — ставит в универсальную `~/.agents/skills/`. В Windows символическая ссылка автоматически заменяется на junction; если ссылки запрещены, папка копируется.

### Поддерживаемые агенты

| Агент | Имя для `--agent` | Папка для пользователя | Папка проекта |
| --- | --- | --- | --- |
| Claude Code | `claude` | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `codex` | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `cursor` | `~/.cursor/skills/` | `.cursor/skills/` |
| Gemini CLI | `gemini` | `~/.gemini/skills/` | `.gemini/skills/` |
| GitHub Copilot | `copilot` | `~/.copilot/skills/` | `.github/skills/` |
| OpenCode | `opencode` | `~/.config/opencode/skills/` | `.opencode/skills/` |
| Cline | `cline` | `~/.cline/skills/` | `.cline/skills/` |
| Windsurf / Devin | `windsurf` | `~/.config/devin/skills/` | `.devin/skills/` |
| Любой агент, читающий `.agents/skills` | `agents` | `~/.agents/skills/` | `.agents/skills/` |

Codex, Cursor, Copilot, OpenCode, Windsurf и другие также читают `~/.agents/skills/`, поэтому `--agent agents` (или `--agent all`) — хороший запасной вариант для агентов, которых нет в таблице. Установщик всегда создаёт папку с именем `ui-design-references` (имя берётся из `SKILL.md`).

### Параметры

```sh
python install.py --list                                   # показать агентов и папки
python install.py --agent claude                           # один агент
python install.py --agent claude,cursor,codex              # несколько
python install.py --agent all                              # все известные агенты
python install.py --agent claude --scope project --project .   # только в этот проект
python install.py --method copy                            # копировать вместо ссылки
python install.py --force                                  # заменить существующую установку
python install.py --uninstall --agent claude               # удалить (ссылки; копии — с --force)
```

| Флаг | Значение |
| --- | --- |
| `--agent`, `-a` | Имена агентов через запятую или `all`. По умолчанию — автоопределение. |
| `--scope user\|project` | Установка для пользователя (по умолчанию) или в проект. |
| `--project DIR` | Корень проекта для `--scope project` (по умолчанию — текущий каталог). |
| `--method auto\|symlink\|copy` | `auto` (по умолчанию) — ссылка, при неудаче копия. |
| `--force` | Заменить существующую папку или удалить копию при `--uninstall`. |
| `--uninstall` | Удалить скилл у выбранных агентов. |
| `--list` | Показать таблицу выше и выйти. |

### Как работает ссылка

По умолчанию установщик создаёт ссылку, поэтому установленный скилл — это и есть клонированный репозиторий: `git pull` обновляет всех агентов сразу, а `data/` не дублируется. Не перемещайте клон (или после переноса заново выполните `install.py --force`). С `--method copy` скилл самодостаточен и его можно переносить, но для обновления придётся заново запустить установщик.

### Ручная установка

Любой агент, поддерживающий скиллы, подхватит папку, если она лежит в нужном месте. Можно клонировать прямо туда:

```sh
git clone https://github.com/Perdokrull/ui-design-references.git ~/.claude/skills/ui-design-references
```

или скопировать папку (без `.git`):

```sh
cp -r ui-design-references ~/.claude/skills/ui-design-references
```

Замените `~/.claude/skills` на путь из таблицы для вашего агента.

## Использование

Настраивать ничего не нужно: описание скилла говорит агенту подгрузить его, как только задача касается проектирования, редизайна или сборки интерфейса. Можно и позвать явно («используй ui-design-references»).

В командах ниже `$SKILL` — папка скилла. В Claude Code `${CLAUDE_SKILL_DIR}` подставляется автоматически; в других агентах укажите путь установки, например `~/.claude/skills/ui-design-references`.

```sh
python "$SKILL/scripts/openui.py" search "<2-5 описательных слов>"
python "$SKILL/scripts/openui.py" search "swipe card" --app Bevel --section shots
python "$SKILL/scripts/openui.py" app "Bevel"
python "$SKILL/scripts/openui.py" tags
python "$SKILL/scripts/openui.py" tag "Bottom sheet"
python "$SKILL/scripts/openui.py" ref 1641945550
python "$SKILL/scripts/openui.py" media 1641945550
python "$SKILL/scripts/openui.py" info
python "$SKILL/scripts/openui.py" update
```

| Команда | Что делает |
| --- | --- |
| `search QUERY [--limit N] [--section shots\|motion\|appsites] [--app NAME] [--json]` | Ранжирует референсы по тегам, названию, приложению и описанию. |
| `app NAME [--all] [--limit N]` | Путь к гайду приложения и его референсы. |
| `tags` / `tag NAME [--limit N]` | Все 237 тегов взаимодействий / страница одного тега и его референсы. |
| `ref CODE` | Находит гайд по коду референса или старому числовому id. |
| `media CODE [--list] [--max N]` | Скачивает постер-кадры в `.cache/media/<code>/` или просто печатает ссылки. |
| `info` | Статистика корпуса, состояние кэша и коммит upstream. |
| `update` | Обновляет `data/` из upstream (нужны `git` и сеть). |

Данные Open UI — обычный markdown: гайды приложений в `data/guides/apps/<slug>/DESIGN.md`, гайды референсов в `data/guides/references/<code>/DESIGN.md`, инвентарь в `data/library/index/inventory.csv`, гайд для агентов в `data/AI.md`. Для корпуса по веб-платформе читайте `references/modern-web-guidance/GUIDE.md` или используйте необязательный CLI:

```sh
npx -y modern-web-guidance@latest search "<запрос из 2-5 слов>" --skill-version 2026_11_26-0b45137d
npx -y modern-web-guidance@latest retrieve "<id>"
```

## Структура репозитория

```text
ui-design-references/
├── SKILL.md                       точка входа скилла: frontmatter + процесс
├── install.py                     установщик для популярных ИИ-агентов
├── scripts/
│   └── openui.py                  поиск, медиа и обновление (Python stdlib)
├── references/
│   ├── frontend-design.md         дизайн-направление, типографика, тексты (Anthropic)
│   └── modern-web-guidance/       GUIDE.md + 214 гайдов + LICENSE (Apache-2.0)
├── data/                          текстовый снимок 21ar/open-ui (без видео)
│   ├── guides/                    гайды приложений, референсов, тегов, кадров, motion
│   ├── browse/                    страницы тегов и приложений
│   ├── library/index/             inventory.csv, reference-codes.csv
│   └── AI.md, APPS.md, README.md  документация upstream
├── README.md / README.ru.md
├── NOTICE.md                      атрибуция и условия сторонних материалов
└── LICENSE                        MIT для оригинальных частей
```

## Обновление корпуса

`data/` — встроенный снимок (около 78 МБ, 11 000 файлов). Чтобы обновить его:

```sh
python "$SKILL/scripts/openui.py" update
```

Если `data/` уже является git-чекаутом, скрипт выполняет `git pull --ff-only`. Если это встроенный снимок, он заменяет `data/` свежим sparse-чекаутом [21ar/open-ui](https://github.com/21ar/open-ui), содержащим только `browse/`, `guides/` и `library/index/` (только текст, без видео). После этого `info` показывает коммит upstream.

## Атрибуция и лицензия

| Часть | Источник | Условия |
| --- | --- | --- |
| `data/` | [21ar/open-ui](https://github.com/21ar/open-ui) | Лицензия upstream не указана; включено как есть, права у авторов |
| `references/frontend-design.md` | скилл Anthropic `frontend-design` | Лицензия upstream не указана; включено как есть, права у Anthropic |
| `references/modern-web-guidance/` | [GoogleChrome/modern-web-guidance-src](https://github.com/GoogleChrome/modern-web-guidance-src) | Apache-2.0 (лицензия приложена) |
| `scripts/openui.py`, `install.py`, `SKILL.md`, документация | этот репозиторий | MIT |

Полное заявление — в [NOTICE.md](NOTICE.md). Если вам принадлежат включённые здесь материалы и вы хотите их изменить или удалить, откройте issue.

## Благодарности

- [Open UI](https://openui.lol/) от 21ar — библиотека референсов взаимодействий.
- [Anthropic](https://github.com/anthropics/skills) — скилл `frontend-design`.
- [Команда Chrome](https://developer.chrome.com/docs/modern-web-guidance) — modern web guidance.
