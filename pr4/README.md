# ParcelFlow

Расчёт стоимости и статусы доставки посылок. Flask, JSON-хранилище. Python 3.11+.

## Запуск
```bash
pip install -r requirements.txt
playwright install chromium
python app.py                 # http://127.0.0.1:5000
python -m pytest              # unit + E2E
```

## Quality Gate
```bash
cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```
Коммит блокируется при ошибках Ruff, форматирования или unit-тестов.

## Структура
| Модуль | Ответственность |
|---|---|
| `parcelflow/models.py` | dataclass, статусы, исключения |
| `parcelflow/pricing.py` | тарифы (Strategy) и расчёт |
| `parcelflow/validation.py` | проверка входных данных |
| `parcelflow/storage.py` | чтение и запись JSON |
| `parcelflow/service.py` | бизнес-сценарии |
| `parcelflow/web.py` | Flask и HTML |
| `app.py` | точка входа |

## Метрики
| Показатель | Было (v1) | Стало (v2) |
|---|---|---|
| Ошибки Ruff (E,F,I,UP,B,SIM,C90) | 29 | 0 |
| Замечания Pylint (без проверки docstring) | 19 | 2 |
| Макс. цикломатическая сложность (radon) | 41 | 9 |
| Модулей (без `__init__.py`) | 1 | 7 |

Замеры:
```bash
ruff check --select E,F,I,UP,B,SIM,C90 --statistics .
radon cc -s -a app.py parcelflow
pylint --disable=C0114,C0115,C0116 app.py parcelflow
```
Команды для v2; для v1 (`git checkout v1`) без аргумента `parcelflow` и с `ruff check --isolated`.
