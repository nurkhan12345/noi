# Порядок действий (терминал Git Bash)

Распакуйте `parcelflow-kit`, рядом создайте пустую папку `parcelflow` и работайте в ней.
Папка `final/` нужна только для просмотра и запуска: в репозиторий её не копируйте.

## v1
```bash
cp -r ../parcelflow-kit/v1/. .
python -m venv .venv
source .venv/Scripts/activate      # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
git init -b main
git add . && git commit -m "feat: ParcelFlow v1 (legacy)"
gh repo create parcelflow --public --source=. --push
git tag v1 && git push origin v1
gh issue create --title "E2E baseline and v1 metrics" --body "Fix current behaviour"
gh issue create --title "Domain models and pricing strategy" --body "Remove if/elif"
gh issue create --title "Split into layers" --body "Remove god module"
gh issue create --title "Quality gate and README" --body "Ruff, pre-commit, metrics"
```

## PR #1: E2E на v1
```bash
git switch -c test/1-e2e-baseline
cp -r ../parcelflow-kit/pr1/. .
python -m pytest tests/e2e
git add tests && git commit -m "test: e2e baseline"
git add docs && git commit -m "docs: v1 metrics"
git push -u origin HEAD
gh pr create --title "E2E baseline" --body "Closes #1"
gh pr merge --merge --delete-branch
git switch main && git pull
```

## PR #2: модели и Strategy
```bash
git switch -c refactor/2-domain
cp -r ../parcelflow-kit/pr2/. .
python -m pytest tests/unit
git add parcelflow/__init__.py parcelflow/models.py && git commit -m "refactor: models"
git add parcelflow/pricing.py && git commit -m "refactor: pricing strategy"
git add tests/unit && git commit -m "test: pricing"
git push -u origin HEAD
gh pr create --title "Domain and pricing" --body "Closes #2"
gh pr merge --merge --delete-branch
git switch main && git pull
```

## PR #3: слои
```bash
git switch -c refactor/3-layers
cp -r ../parcelflow-kit/pr3/. .
python -m pytest tests
git add parcelflow/validation.py parcelflow/storage.py && git commit -m "refactor: storage and validation"
git add parcelflow/service.py tests/unit && git commit -m "refactor: service layer"
git add parcelflow/web.py app.py && git commit -m "refactor: web layer"
git push -u origin HEAD
gh pr create --title "Split into layers" --body "Closes #3"
gh pr merge --merge --delete-branch
git switch main && git pull
```

## PR #4: Quality Gate
```bash
git switch -c chore/4-quality-gate
cp -r ../parcelflow-kit/pr4/. .
cp scripts/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
git add pyproject.toml && git commit -m "chore: ruff config"
git add scripts && git commit -m "chore: pre-commit hook"
git add README.md && git commit -m "docs: README with metrics"
git push -u origin HEAD
gh pr create --title "Quality gate" --body "Closes #4"
gh pr merge --merge --delete-branch
git switch main && git pull
```

## Демо Quality Gate
```bash
echo "import os" >> parcelflow/pricing.py
git commit -am "demo"              # коммит должен быть отклонён
git restore --staged --worktree parcelflow/pricing.py
```
