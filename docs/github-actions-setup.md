# Configuration GitHub Actions pour SecuBot

## Vue d'ensemble

SecuBot utilise GitHub Actions pour une pipeline CI/CD complète incluant:

- Tests automatisés multi-plateformes
- Analyse de sécurité (Bandit, Safety)
- Vérification de qualité de code (Black, Flake8, isort, MyPy)
- Rapports de couverture de code

## Workflows disponibles

### 1. Tests (`tests.yml`)

- **Déclencheurs**: Push et PR sur `main` et `develop`
- **Matrices**:
  - OS: Ubuntu, macOS, Windows
  - Python: 3.9, 3.10, 3.11, 3.12
- **Actions**:
  - Exécution de pytest avec couverture
  - Upload des rapports vers Codecov
  - Vérification du seuil de couverture (70%)

### 2. Sécurité (`security.yml`)

- **Déclencheurs**: Push, PR, et scan quotidien à 2h UTC
- **Actions**:
  - Scan Bandit pour vulnérabilités Python
  - Vérification Safety pour dépendances vulnérables
  - Génération de rapports JSON
  - Échec si vulnérabilités HIGH détectées

### 3. Linting (`lint.yml`)

- **Déclencheurs**: Push et PR sur `main` et `develop`
- **Actions**:
  - Vérification formatage Black
  - Vérification tri des imports (isort)
  - Linting Flake8
  - Vérification de types MyPy (non-bloquant)

## Configuration des secrets GitHub

### Secrets optionnels

Bien que SecuBot puisse fonctionner sans secrets GitHub Actions pour les tests unitaires (ils utilisent des mocks), vous pouvez configurer ces secrets pour des tests d'intégration:

1. **Accéder aux secrets GitHub**:

   ```
   GitHub Repository → Settings → Secrets and variables → Actions
   ```

2. **Secrets recommandés**:

   | Nom du secret | Description | Requis |
   |---------------|-------------|---------|
   | `CODECOV_TOKEN` | Token pour upload de couverture | Non* |

   *Non requis pour les dépôts publics

### Configuration de Codecov (optionnel)

Pour activer les rapports de couverture de code:

1. **S'inscrire sur Codecov**:
   - Aller sur <https://codecov.io>
   - Se connecter avec GitHub
   - Autoriser l'accès au dépôt SecuBot

2. **Ajouter le token** (si dépôt privé):

   ```bash
   # Récupérer le token depuis Codecov dashboard
   # Ajouter dans GitHub: Settings → Secrets → New repository secret
   # Nom: CODECOV_TOKEN
   # Valeur: votre-token-codecov
   ```

3. **Badge de couverture** (optionnel):
   Ajouter dans README.md:

   ```markdown
   [![codecov](https://codecov.io/gh/wngonkou/SecuBot/branch/main/graph/badge.svg)](https://codecov.io/gh/wngonkou/SecuBot)
   ```

## Exécution locale des vérifications

Avant de pousser du code, vous pouvez exécuter les vérifications localement:

### Tests

```bash
pytest --verbose --cov=src --cov-report=term-missing
```

### Sécurité

```bash
# Scan Bandit
bandit -r src/

# Vérification Safety
safety check
```

### Linting

```bash
# Formatage Black (auto-fix)
black src/ tests/

# Tri imports (auto-fix)
isort src/ tests/

# Vérification Flake8
flake8 src/ tests/

# Vérification types
mypy src/
```

### Tout en une commande

```bash
# Formater le code
black src/ tests/ && isort src/ tests/

# Vérifier qualité et sécurité
flake8 src/ tests/ && bandit -r src/ && safety check

# Exécuter les tests
pytest --verbose --cov=src --cov-report=term-missing
```

## Pre-commit hooks (optionnel)

Pour automatiser les vérifications avant chaque commit:

1. **Installer pre-commit**:

   ```bash
   pip install pre-commit
   ```

2. **Créer `.pre-commit-config.yaml`**:

   ```yaml
   repos:
     - repo: https://github.com/psf/black
       rev: 24.10.0
       hooks:
         - id: black

     - repo: https://github.com/pycqa/isort
       rev: 5.13.2
       hooks:
         - id: isort

     - repo: https://github.com/pycqa/flake8
       rev: 7.1.1
       hooks:
         - id: flake8

     - repo: https://github.com/PyCQA/bandit
       rev: 1.8.0
       hooks:
         - id: bandit
           args: ['-c', '.bandit']
   ```

3. **Installer les hooks**:

   ```bash
   pre-commit install
   ```

## Interprétation des résultats

### Badges de statut

Ajouter ces badges dans README.md pour afficher le statut:

```markdown
![Tests](https://github.com/wngonkou/SecuBot/workflows/Tests/badge.svg)
![Security](https://github.com/wngonkou/SecuBot/workflows/Security%20Scan/badge.svg)
![Lint](https://github.com/wngonkou/SecuBot/workflows/Lint/badge.svg)
```

### Rapports d'artefacts

Les workflows génèrent des rapports téléchargeables:

1. **Accéder aux artefacts**:

   ```
   GitHub Repository → Actions → Sélectionner un workflow run → Artifacts
   ```

2. **Artefacts disponibles**:
   - `bandit-security-report`: Rapport JSON Bandit (30 jours)
   - `safety-vulnerability-report`: Rapport JSON Safety (30 jours)
   - `coverage-report`: Rapport HTML de couverture (30 jours)

### Gestion des échecs

**Workflow échoue - Tests**:

- Vérifier les logs du job qui a échoué
- Reproduire localement avec la même version Python
- Vérifier si c'est spécifique à un OS

**Workflow échoue - Sécurité**:

- Examiner `bandit-report.json` dans les artefacts
- Corriger les vulnérabilités HIGH/MEDIUM
- Mettre à jour les dépendances vulnérables

**Workflow échoue - Linting**:

- Exécuter `black src/ tests/` pour auto-formater
- Exécuter `isort src/ tests/` pour trier imports
- Corriger manuellement les erreurs Flake8

## Sécurité et bonnes pratiques

### Secrets sensibles

- ❌ **Ne JAMAIS** commiter `.env` avec vraies clés API
- ✅ Utiliser GitHub Secrets pour CI/CD
- ✅ `.env` est dans `.gitignore`

### Vault en CI/CD

Les tests unitaires n'ont **pas besoin** de Vault réel:

- Utilisent des mocks (`mock_vault_client`)
- Testent la logique de fallback
- Pas de secrets réels requis

Pour tests d'intégration avec Vault (optionnel):

- Utiliser Vault en mode dev dans le workflow
- Ne pas utiliser de vraies clés API
- Nettoyer après les tests

### Dépendances

- `requirements.txt`: Production uniquement
- `requirements-dev.txt`: Développement et CI/CD
- Versions épinglées pour reproductibilité

## Maintenance

### Mise à jour des actions GitHub

Vérifier régulièrement les nouvelles versions:

- `actions/checkout@v4`
- `actions/setup-python@v5`
- `codecov/codecov-action@v4`

### Mise à jour des dépendances

```bash
# Vérifier les mises à jour
pip list --outdated

# Mettre à jour requirements
pip install --upgrade <package>
pip freeze > requirements.txt

# Vérifier la sécurité
safety check
```

## Troubleshooting

### Problème: Coverage trop basse

**Solution**: Ajouter plus de tests unitaires, viser 80%+

### Problème: MyPy erreurs

**Solution**: MyPy est non-bloquant, corriger progressivement

### Problème: Safety signale vulnérabilités

**Solution**:

```bash
# Identifier la dépendance
safety check --json

# Mettre à jour
pip install --upgrade <package-vulnérable>
```

### Problème: Bandit false positives

**Solution**: Ajouter dans `.bandit`:

```ini
[bandit]
skips = B101  # Exemple: skip assert_used
```

## Ressources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Pytest Documentation](https://docs.pytest.org/)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [Black Documentation](https://black.readthedocs.io/)
- [Codecov Documentation](https://docs.codecov.com/)
