# Documentation CI/CD - SecuBot

## Vue d'ensemble

SecuBot implémente une pipeline CI/CD complète et sécurisée utilisant GitHub Actions avec plusieurs workflows spécialisés pour garantir la qualité, la sécurité et la fiabilité du code.

## Table des matières

- [Architecture de la pipeline](#architecture-de-la-pipeline)
- [Workflows GitHub Actions](#workflows-github-actions)
- [Pre-commit Hooks](#pre-commit-hooks)
- [Outils de sécurité](#outils-de-sécurité)
- [Configuration locale](#configuration-locale)
- [Badges et statuts](#badges-et-statuts)
- [Dépannage](#dépannage)

---

## Architecture de la pipeline

### Flux de développement

```
┌─────────────────┐
│   Développeur   │
└────────┬────────┘
         │
         ├─ git add
         │
         ├─ git commit ──► Pre-commit hooks (local)
         │                 ├─ Black (formatage)
         │                 ├─ isort (imports)
         │                 ├─ Flake8 (linting)
         │                 ├─ Bandit (sécurité)
         │                 └─ detect-secrets
         │
         ├─ git push
         │
         ▼
┌─────────────────────────────────────────────────────┐
│            GitHub Actions (CI/CD)                   │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────┐ │
│  │ CI/CD Pipeline│  │ Secret Scan  │  │  Tests   │ │
│  └──────┬───────┘  └──────┬───────┘  └────┬─────┘ │
│         │                  │                │       │
│         ├─ Lint            ├─ Gitleaks      ├─ Pytest│
│         ├─ Test            ├─ TruffleHog    ├─ Coverage│
│         ├─ Security        ├─ Custom scan   └─ Multi-OS│
│         ├─ Build           └─ Git history          │
│         └─ Summary                                 │
│                                                     │
└─────────────────────────────────────────────────────┘
         │
         ▼
    ✅ Merge / Deploy
```

### Principes de la pipeline

1. **Shift-left Security** - Détection précoce des problèmes
2. **Fail-fast** - Arrêt rapide en cas d'erreur critique
3. **Parallélisation** - Exécution simultanée des jobs indépendants
4. **Feedback rapide** - Résultats en < 5 minutes
5. **Reproductibilité** - Même résultat en local et en CI

---

## Workflows GitHub Actions

### 1. CI/CD Pipeline (`ci.yml`)

Pipeline principale exécutant tous les contrôles de qualité.

**Déclencheurs:**

- Push sur `main` et `develop`
- Pull requests vers `main` et `develop`
- Déclenchement manuel

**Jobs:**

#### Job 1: Lint (Code Quality)

```yaml
- Black (formatage)
- isort (imports)
- Flake8 (linting)
- MyPy (types, non-bloquant)
```

**Durée:** ~2 min

#### Job 2: Test (Tests unitaires)

```yaml
Matrice:
  - OS: Ubuntu, macOS, Windows
  - Python: 3.9, 3.10, 3.11, 3.12 (réduite)

Actions:
  - Pytest avec couverture
  - Upload Codecov (Ubuntu 3.11 uniquement)
  - Vérification seuil 70%
```

**Durée:** ~5-10 min (parallèle)

#### Job 3: Security (Analyse sécurité)

```yaml
- Bandit (sécurité Python)
- Safety (vulnérabilités dépendances)
- Rapports JSON
- Alerte si HIGH severity
```

**Durée:** ~2 min

#### Job 4: Build (Construction package)

```yaml
- Build du package Python
- Vérification import
- Upload artifacts (dist/)
```

**Durée:** ~1 min

#### Job 5: Summary (Résumé)

```yaml
- Tableau récapitulatif
- Statut global ✅/❌
```

**Configuration:**

```yaml
# Dépendances entre jobs
lint → test → build → summary
       ↓
    security → build → summary
```

---

### 2. Security Scan (`security-scan.yml`)

Pipeline dédiée au scan approfondi de secrets.

**Déclencheurs:**

- Push sur `main`, `develop`, `feature/*`
- Pull requests
- **Scan quotidien à 3h UTC**
- Déclenchement manuel

**Jobs:**

#### Job 1: Gitleaks

```yaml
- Scan avec Gitleaks Action
- Détection de secrets dans code + historique
- Configuration: .gitleaks.toml
```

#### Job 2: TruffleHog

```yaml
- Scan avec TruffleHog OSS
- Secrets vérifiés uniquement (--only-verified)
- Validation en ligne
```

#### Job 3: Custom Secret Scan

```yaml
Patterns détectés:
  - Clés API Anthropic (sk-ant-*)
  - Tokens Vault (hvs.*)
  - AWS, GitHub, Google, Slack tokens
  - Clés privées RSA
  - Mots de passe hardcodés

Vérifications:
  - .env n'est PAS dans git
  - .gitignore contient les entrées requises
```

#### Job 4: Git History Audit

```yaml
- Installation git-secrets (AWS Labs)
- Scan historique Git complet
- Recommandations si secrets trouvés
```

#### Job 5: Environment Variables Check

```yaml
- Vérifie .env.example existe
- Pas de vraies clés dans .env.example
- Variables documentées
```

#### Job 6: Security Report

```yaml
- Rapport consolidé
- Tableau récapitulatif
- Instructions de remédiation
```

**Durée totale:** ~3-5 min

---

### 3. Tests (`tests.yml`)

Pipeline spécialisée pour les tests multi-plateformes.

**Configuration:**

```yaml
Matrice complète:
  - OS: Ubuntu, macOS, Windows
  - Python: 3.9, 3.10, 3.11, 3.12

Features:
  - Couverture de code
  - Upload Codecov
  - Rapports HTML
  - Seuil: 70%
```

---

### 4. Lint (`lint.yml`)

Pipeline de qualité de code dédiée.

```yaml
Checks:
  - Black (formatage)
  - isort (imports)
  - Flake8 (linting)
  - MyPy (types, non-bloquant)
```

---

### 5. Security (`security.yml`)

Pipeline de sécurité standard.

```yaml
Scans:
  - Bandit (code Python)
  - Safety (dépendances)

Fréquence:
  - À chaque push/PR
  - Quotidien à 2h UTC
```

---

## Pre-commit Hooks

Les hooks pre-commit s'exécutent **localement** avant chaque commit pour détecter les problèmes tôt.

### Installation

```bash
# Installer pre-commit
pip install pre-commit

# Installer les hooks
pre-commit install
pre-commit install --hook-type commit-msg
```

### Hooks configurés

#### 1. Hooks généraux (12 hooks)

```yaml
- trailing-whitespace      # Espaces en fin de ligne
- end-of-file-fixer       # Ligne vide EOF
- check-yaml              # Syntaxe YAML
- check-toml              # Syntaxe TOML
- check-json              # Syntaxe JSON
- check-added-large-files # Fichiers > 500KB
- check-merge-conflict    # Marqueurs de conflit
- check-case-conflict     # Conflits de casse
- detect-private-key      # Clés privées
- mixed-line-ending       # Force LF (Unix)
- check-executables-have-shebangs
- check-shebang-scripts-are-executable
```

#### 2. Python - Qualité

```yaml
- Black (formatage auto)
- isort (tri imports)
- Flake8 (linting + plugins)
  - flake8-docstrings
  - flake8-bugbear
  - flake8-comprehensions
  - flake8-simplify
```

#### 3. Sécurité

```yaml
- Bandit (scan sécurité Python)
- detect-secrets (détection secrets + baseline)
- Safety (vulnérabilités dépendances)
```

#### 4. Autres

```yaml
- MyPy (vérification types)
- markdownlint (linting Markdown)
- conventional-commit (format commit)
```

### Format de commit conventionnel

**Format requis:**

```
type(scope): message

Types acceptés:
  - feat     # Nouvelle fonctionnalité
  - fix      # Correction de bug
  - docs     # Documentation
  - style    # Formatage (pas de changement code)
  - refactor # Refactoring
  - test     # Ajout/modification tests
  - chore    # Tâches maintenance
  - ci       # CI/CD
  - perf     # Performance
  - build    # Build/dépendances
```

**Exemples:**

```bash
✅ feat(vault): add token rotation support
✅ fix(config): handle missing API key gracefully
✅ docs(readme): update installation instructions
✅ ci(github): add security scan workflow

❌ updated files
❌ Fixed bug
❌ WIP
```

### Exécution manuelle

```bash
# Tous les hooks sur tous les fichiers
pre-commit run --all-files

# Hook spécifique
pre-commit run black --all-files
pre-commit run detect-secrets --all-files

# Mettre à jour les hooks
pre-commit autoupdate
```

---

## Outils de sécurité

### 1. Gitleaks

**Configuration:** `.gitleaks.toml`

**Détecte:**

- 20+ patterns de secrets
- Clés API (Anthropic, AWS, GitHub, Google, etc.)
- Tokens (Vault, Slack, NPM, PyPI)
- Clés privées
- JWT tokens
- Connection strings

**Allowlist:**

- Documentation (docs/)
- Fichiers d'exemple (.env.example)
- Tests (tests/)
- Tokens de test (sk-ant-test-*)

**Utilisation:**

```bash
# Installation
brew install gitleaks  # macOS
# ou télécharger depuis GitHub Releases

# Scan
gitleaks detect --config .gitleaks.toml
```

---

### 2. detect-secrets

**Configuration:**

- `.secrets.baseline` - Baseline des secrets connus
- `.detect-secrets.toml` - Configuration

**Baseline:**

```json
{
  "version": "1.5.0",
  "plugins_used": [22 plugins],
  "results": {
    "README.md": [1 secret],
    "docs/vault-setup.md": [5 secrets],
    "src/config.py": [2 secrets]
  }
}
```

Tous marqués comme `"is_secret": false` (faux positifs).

**Utilisation:**

```bash
# Scanner
detect-secrets scan --baseline .secrets.baseline

# Auditer
detect-secrets audit .secrets.baseline

# Script helper
./scripts/scan-secrets.sh scan
./scripts/scan-secrets.sh audit
./scripts/scan-secrets.sh stats
```

---

### 3. Bandit

**Configuration:** `.bandit` (YAML)

**Scan:**

- Vulnérabilités Python
- Injections SQL
- Hardcoded passwords
- Cryptographie faible
- etc.

**Exclusions:**

- venv/, tests/, docs/
- **pycache**

**Utilisation:**

```bash
# Scan
bandit -r src/

# Avec config
bandit -c .bandit -r src/

# Rapport JSON
bandit -r src/ -f json -o report.json
```

---

### 4. Safety

**Fonction:** Vérifie les vulnérabilités des dépendances Python.

**Base de données:** SafetyCLI (anciennement PyUp)

**Utilisation:**

```bash
# Check
safety check

# Rapport JSON
safety check --json

# Avec requirements
safety check -r requirements.txt
```

**Note:** Safety affiche un avertissement de déprécation pour la commande `check`. Passer à `safety scan` recommandé.

---

## Configuration locale

### Scripts utilitaires

#### 1. `scripts/run-checks.sh`

Exécute toutes les vérifications localement avant push.

```bash
./scripts/run-checks.sh
```

**Vérifie:**

- Black formatage
- isort imports
- Flake8 linting
- MyPy types (non-bloquant)
- Bandit sécurité
- Safety vulnérabilités
- Pytest tests

#### 2. `scripts/fix-formatting.sh`

Auto-corrige le formatage du code.

```bash
./scripts/fix-formatting.sh
```

**Actions:**

- Black (formatage)
- isort (imports)

#### 3. `scripts/scan-secrets.sh`

Utilitaire pour detect-secrets.

```bash
# Initialiser baseline
./scripts/scan-secrets.sh init

# Scanner
./scripts/scan-secrets.sh scan

# Auditer
./scripts/scan-secrets.sh audit

# Mettre à jour
./scripts/scan-secrets.sh update

# Statistiques
./scripts/scan-secrets.sh stats
```

### Environnement de développement

#### Configuration recommandée

**VSCode:**

```json
{
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "python.formatting.provider": "black",
  "editor.formatOnSave": true,
  "python.linting.banditEnabled": true
}
```

**PyCharm:**

- Enable Black formatter
- Enable Flake8 inspection
- Install pre-commit plugin

#### Extensions VSCode recommandées

```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.vscode-pylance",
    "ms-python.black-formatter",
    "ms-python.flake8",
    "timonwong.shellcheck",
    "redhat.vscode-yaml",
    "DavidAnson.vscode-markdownlint"
  ]
}
```

---

## Badges et statuts

### Badges disponibles

```markdown
[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Tests](https://github.com/wngonkou/SecuBot/workflows/Tests/badge.svg)](https://github.com/wngonkou/SecuBot/actions)
[![CI/CD](https://github.com/wngonkou/SecuBot/workflows/CI%2FCD%20Pipeline/badge.svg)](https://github.com/wngonkou/SecuBot/actions)
[![Security Scan](https://github.com/wngonkou/SecuBot/workflows/Security%20-%20Secret%20Scan/badge.svg)](https://github.com/wngonkou/SecuBot/actions)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://github.com/pre-commit/pre-commit)
[![Vault](https://img.shields.io/badge/HashiCorp-Vault-7B42BC?logo=vault)](https://www.vaultproject.io/)
[![Anthropic](https://img.shields.io/badge/Powered%20by-Claude-orange)](https://www.anthropic.com/)
```

### Codecov (optionnel)

**Configuration:**

1. S'inscrire sur [codecov.io](https://codecov.io)
2. Connecter le dépôt SecuBot
3. Ajouter le token dans GitHub Secrets: `CODECOV_TOKEN`
4. Le badge s'affichera automatiquement

```markdown
[![codecov](https://codecov.io/gh/wngonkou/SecuBot/branch/main/graph/badge.svg)](https://codecov.io/gh/wngonkou/SecuBot)
```

---

## Dépannage

### Problème: Pre-commit hooks échouent

**Solution:**

```bash
# Réinstaller les hooks
pre-commit clean
pre-commit install --install-hooks

# Mettre à jour
pre-commit autoupdate
```

### Problème: Black et Flake8 en conflit

**Cause:** Configuration incompatible

**Solution:** Vérifier `.flake8`:

```ini
ignore = E203, W503, E501
max-line-length = 88
```

### Problème: MyPy erreurs import

**Cause:** Stubs de types manquants

**Solution:**

```bash
pip install types-requests types-PyYAML
```

### Problème: detect-secrets baseline obsolète

**Solution:**

```bash
# Régénérer
detect-secrets scan --baseline .secrets.baseline

# Auditer
detect-secrets audit .secrets.baseline
```

### Problème: Safety vulnérabilités

**Solution:**

```bash
# Identifier
safety check --json

# Mettre à jour
pip install --upgrade <package-vulnérable>
pip freeze > requirements.txt
```

### Problème: GitHub Actions timeout

**Cause:** Jobs trop longs

**Solution:**

- Réduire matrice de tests
- Paralléliser davantage
- Augmenter timeout dans workflow

### Problème: Secrets détectés dans historique Git

**Solution:**

**Option 1:** BFG Repo-Cleaner (recommandé)

```bash
# Télécharger BFG
wget https://repo1.maven.org/maven2/com/madgag/bfg/1.14.0/bfg-1.14.0.jar

# Supprimer le secret
java -jar bfg-1.14.0.jar --replace-text passwords.txt

# Nettoyer
git reflog expire --expire=now --all
git gc --prune=now --aggressive
```

**Option 2:** git-filter-repo

```bash
pip install git-filter-repo

git filter-repo --invert-paths --path secret-file.txt
```

**ATTENTION:** Ces opérations réécrivent l'historique. Nécessite force push.

### Problème: Workflow ne se déclenche pas

**Vérifications:**

1. Nom du workflow correct dans `.github/workflows/`
2. Syntaxe YAML valide
3. Branche correspond aux déclencheurs
4. Actions activées dans repo settings

### Problème: Artifacts non disponibles

**Cause:** Rétention expirée (défaut: 30 jours)

**Solution:** Télécharger pendant la période de rétention ou augmenter:

```yaml
retention-days: 90
```

---

## Métriques et KPIs

### Métriques de qualité

- **Couverture de code:** > 70% (objectif: 80%)
- **Complexité cyclomatique:** < 15
- **Vulnérabilités:** 0 HIGH/CRITICAL
- **Secrets exposés:** 0
- **Durée pipeline:** < 5 min

### Métriques de performance

- **Tests:** ~5-10 min (parallèle)
- **Linting:** ~2 min
- **Security scan:** ~3-5 min
- **Build:** ~1 min

### Objectifs

- ✅ 100% des commits passent pre-commit
- ✅ 95%+ des PRs passent CI sans modification
- ✅ Scan de secrets quotidien
- ✅ Vulnérabilités corrigées sous 48h

---

## Ressources

### Documentation officielle

- [GitHub Actions](https://docs.github.com/en/actions)
- [pre-commit](https://pre-commit.com/)
- [Black](https://black.readthedocs.io/)
- [Flake8](https://flake8.pycqa.org/)
- [Bandit](https://bandit.readthedocs.io/)
- [detect-secrets](https://github.com/Yelp/detect-secrets)
- [Gitleaks](https://github.com/gitleaks/gitleaks)
- [Safety](https://docs.pyup.io/docs/safety-20-policy-file)
- [Codecov](https://docs.codecov.com/)

### Guides SecuBot

- [Installation](../README.md)
- [Configuration Vault](vault-setup.md)
- [GitHub Actions Setup](github-actions-setup.md)
- [Contributing](../CONTRIBUTING.md)

---

## Changelog

### v1.1.0 (2026-01-17)

- ✨ Pipeline CI/CD complète
- 🔒 Scan de secrets multi-outils
- 🎯 Pre-commit hooks configurés
- 📊 Badges GitHub Actions
- 📝 Documentation CI/CD

### v1.0.0 (2026-01-04)

- 🎉 Version initiale
- ⚙️ Configuration de base
- 🔐 Intégration HashiCorp Vault

---

**Maintenu par:** William Ngonkou
**Dernière mise à jour:** 2026-01-17
**Version:** 1.1.0
