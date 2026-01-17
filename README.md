# 🛡️ SecuBot - AI-Powered Cybersecurity Learning Assistant

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Tests](https://github.com/wngonkou/SecuBot/workflows/Tests/badge.svg)](https://github.com/wngonkou/SecuBot/actions)
[![CI/CD](https://github.com/wngonkou/SecuBot/workflows/CI%2FCD%20Pipeline/badge.svg)](https://github.com/wngonkou/SecuBot/actions)
[![Security Scan](https://github.com/wngonkou/SecuBot/workflows/Security%20-%20Secret%20Scan/badge.svg)](https://github.com/wngonkou/SecuBot/actions)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://github.com/pre-commit/pre-commit)
[![Vault](https://img.shields.io/badge/HashiCorp-Vault-7B42BC?logo=vault)](https://www.vaultproject.io/)
[![Anthropic](https://img.shields.io/badge/Powered%20by-Claude-orange)](https://www.anthropic.com/)

SecuBot est un assistant d'apprentissage intelligent alimenté par Claude (Anthropic) conçu pour aider les étudiants et professionnels à maîtriser les concepts de cybersécurité de manière interactive et pédagogique.

## 🌟 Fonctionnalités

- **Apprentissage interactif** : Posez des questions en langage naturel sur n'importe quel concept de cybersécurité
- **Explications adaptatives** : Ajuste automatiquement le niveau de détail selon votre compréhension
- **Exemples pratiques** : Fournit des scénarios réels et des cas d'usage concrets
- **Domaines couverts** :
  - Sécurité des réseaux (Firewalls, VPN, IDS/IPS)
  - Cryptographie (Chiffrement, Hashing, PKI)
  - Sécurité applicative (OWASP, Vulnérabilités web)
  - DevSecOps et sécurité CI/CD
  - Cloud Security (AWS, Azure, GCP)
  - Incident Response & Forensics
  - Conformité (ISO 27001, NIST, GDPR)

## 🏗️ Architecture

```
SecuBot/
├── src/
│   ├── config.py          # Gestion sécurisée de la configuration
│   ├── vault_manager.py   # Gestionnaire HashiCorp Vault
│   └── secubot.py         # Agent IA principal
├── tests/                 # Tests unitaires (à venir)
├── docs/                  # Documentation détaillée
├── .env                   # Variables d'environnement (non versionnées)
├── .env.example           # Template de configuration
├── requirements.txt       # Dépendances Python
└── README.md             # Ce fichier
```

## 🚀 Installation

### Prérequis

- Python 3.9 ou supérieur
- Une clé API Anthropic ([obtenir une clé](https://console.anthropic.com))
- Git

### Étapes d'installation

1. **Cloner le repository**

   ```bash
   git clone https://github.com/wngonkou/SecuBot.git
   cd SecuBot
   ```

2. **Créer un environnement virtuel**

   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Sur Windows: venv\Scripts\activate
   ```

3. **Installer les dépendances**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configurer les variables d'environnement**

   ```bash
   cp .env.example .env
   ```

   Éditez `.env` et ajoutez votre clé API :

   ```
   ANTHROPIC_API_KEY=sk-ant-api03-votre-clé-ici
   ```

5. **Lancer SecuBot**

   ```bash
   python src/secubot.py
   ```

## 💻 Utilisation

### Interface en ligne de commande

Une fois lancé, SecuBot présente une interface interactive :

```
🛡️ Bienvenue dans SecuBot !

Votre assistant IA pour apprendre la cybersécurité

Vous : C'est quoi une attaque par phishing ?

SecuBot : Le phishing est une technique d'attaque...
```

### Commandes disponibles

- `/help` - Afficher l'aide et les fonctionnalités
- `/clear` - Effacer l'historique de conversation
- `/quit` ou `/exit` - Quitter l'application

### Exemples de questions

```
C'est quoi une attaque DDoS et comment s'en protéger ?
Explique-moi la différence entre chiffrement symétrique et asymétrique
Comment fonctionne un firewall ?
Quelles sont les vulnérabilités OWASP Top 10 ?
Comment sécuriser une API REST ?
Qu'est-ce que le principe du moindre privilège ?
```

## 🔒 Sécurité

Ce projet suit les meilleures pratiques DevSecOps :

- **Gestion des secrets avec HashiCorp Vault** : Stockage sécurisé des clés API
- **Policy restrictive** : Token Vault avec accès lecture seule
- **Fallback automatique** : Bascule sur variables d'environnement si Vault indisponible
- **Validation des entrées** : Protection contre les injections
- **Logging structuré** : Traçabilité des opérations
- **Rate limiting** : Protection contre les abus d'API

### 🔐 Configuration HashiCorp Vault

SecuBot utilise HashiCorp Vault pour gérer les secrets de manière sécurisée.

#### Installation de Vault (Docker)

```bash
# Lancer Vault en mode développement
docker run -d --name vault-dev \
  --cap-add=IPC_LOCK \
  -p 8200:8200 \
  -e 'VAULT_DEV_ROOT_TOKEN_ID=dev-root-token' \
  -e 'VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200' \
  hashicorp/vault
```

#### Configuration des secrets

```bash
# Variables d'environnement
export VAULT_ADDR='http://127.0.0.1:8200'
export VAULT_TOKEN='dev-root-token'

# Créer la policy SecuBot
vault policy write secubot-policy - <<EOF
path "secret/data/secubot/*" {
  capabilities = ["read"]
}
path "secret/metadata/secubot/*" {
  capabilities = ["list"]
}
EOF

# Stocker la clé API
vault kv put secret/secubot/api-keys anthropic_api_key="sk-ant-api03-..."

# Créer un token applicatif
vault token create -policy="secubot-policy" -ttl=720h -display-name="secubot-app"
```

#### Configuration du fichier .env

```bash
# Vault Configuration
VAULT_ADDR=http://127.0.0.1:8200
VAULT_TOKEN=hvs.CAESIF...  # Token généré ci-dessus
USE_VAULT=true
```

#### Désactiver Vault (optionnel)

Pour utiliser uniquement les variables d'environnement :

```bash
USE_VAULT=false
```

## 🧪 Tests

```bash
# Lancer les tests unitaires
pytest

# Avec couverture de code
pytest --cov=src

# Linting et analyse de sécurité
flake8 src/
bandit -r src/
```

## 🛠️ Technologies utilisées

- **Python 3.9+** - Langage de programmation
- **Anthropic Claude API** - Modèle de langage IA (Sonnet 4)
- **Rich** - Interface CLI colorée et formatée
- **python-dotenv** - Gestion des variables d'environnement
- **structlog** - Logging structuré
- **pytest** - Framework de tests

## 📚 Roadmap

- [ ] Mode quiz interactif avec scoring
- [ ] Génération d'exercices pratiques personnalisés
- [ ] Analyse de code pour détecter les vulnérabilités
- [ ] Intégration avec bases de données CVE/NVD
- [ ] Interface web (Flask/FastAPI)
- [ ] Support multi-langues
- [ ] Export des conversations en markdown
- [ ] Système de progression et badges

## 🤝 Contribution

Les contributions sont les bienvenues ! Voici comment contribuer :

1. Forkez le projet
2. Créez une branche pour votre fonctionnalité (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'Add some AmazingFeature'`)
4. Poussez vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

## 📝 License

Ce projet est sous licence MIT - voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 👤 Auteur

**Votre Nom**

- GitHub: [@votre-username](https://github.com/wngonkou)
- LinkedIn: [Votre Profil](https://linkedin.com/in/william-ngonkou-cybersecurite-grc)

## 🙏 Remerciements

- [Anthropic](https://www.anthropic.com) pour l'API Claude
- La communauté cybersécurité pour l'inspiration
- Tous les contributeurs qui participent à ce projet

## 📞 Contact & Support

Pour toute question ou suggestion :

- Ouvrez une [issue](https://github.com/wngonkou/SecuBot/issues)
- Contactez-moi sur [LinkedIn](https://linkedin.com/in/william-ngonkou-cybersecurite-grc)

---

**⚠️ Note Éthique** : SecuBot est conçu uniquement à des fins éducatives. N'utilisez jamais les connaissances acquises pour des activités malveillantes ou illégales. Respectez toujours les lois et l'éthique en matière de cybersécurité.
