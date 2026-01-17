# 🔐 Guide d'installation et configuration de HashiCorp Vault pour SecuBot

Ce guide détaille l'installation et la configuration de HashiCorp Vault pour gérer les secrets de SecuBot de manière sécurisée.

## ⚠️ Note importante : Architecture hybride (BMAD Exception)

SecuBot utilise une **architecture hybride** pour la gestion des secrets, avec une exception volontaire à la méthodologie BMAD (Backup, Migrate, Adopt, Delete).

### Choix architectural

**Nous avons délibérément choisi de NE PAS supprimer** le système de configuration via fichier `.env`, même après l'adoption de Vault. Voici pourquoi :

#### ✅ Avantages de l'approche hybride

1. **Résilience** : Si Vault est indisponible, l'application continue de fonctionner via le fallback `.env`
2. **Développement local simplifié** : Les développeurs peuvent travailler sans configurer Vault
3. **Flexibilité** : Possibilité de désactiver Vault avec `USE_VAULT=false`
4. **Migration progressive** : Les équipes peuvent adopter Vault à leur rythme

#### Configuration actuelle

```python
# Ordre de priorité :
1. Vault (si USE_VAULT=true et Vault accessible)
2. Fallback automatique sur .env (si Vault indisponible)
3. .env uniquement (si USE_VAULT=false)
```

#### Recommandations par environnement

| Environnement | Configuration recommandée | Raison |
|---------------|---------------------------|--------|
| **Production** | `USE_VAULT=true` + Vault HA | Sécurité maximale |
| **Staging** | `USE_VAULT=true` + Vault | Test de la config production |
| **Développement** | `USE_VAULT=false` OU Vault local | Flexibilité |
| **CI/CD** | Variables d'environnement du CI | Simplicité |

Cette approche priorise la **disponibilité** et l'**expérience développeur** tout en maintenant la **sécurité** via Vault en production.

## 📋 Table des matières

- [Prérequis](#prérequis)
- [Installation](#installation)
  - [Option 1: Docker (Recommandé)](#option-1-docker-recommandé)
  - [Option 2: Installation native](#option-2-installation-native)
- [Configuration initiale](#configuration-initiale)
- [Configuration SecuBot](#configuration-secubot)
- [Gestion des secrets](#gestion-des-secrets)
- [Sécurité et bonnes pratiques](#sécurité-et-bonnes-pratiques)
- [Dépannage](#dépannage)
- [Production](#production)

---

## Prérequis

- Docker et Docker Compose (pour l'installation Docker)
- OU accès root/sudo (pour l'installation native)
- Vault CLI (optionnel mais recommandé)
- Une clé API Anthropic valide

## Installation

### Option 1: Docker (Recommandé)

#### 1.1 Lancer Vault en mode développement

```bash
docker run -d --name vault-dev \
  --cap-add=IPC_LOCK \
  -p 8200:8200 \
  -e 'VAULT_DEV_ROOT_TOKEN_ID=dev-root-token' \
  -e 'VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200' \
  hashicorp/vault
```

**⚠️ Attention**: Ce mode est pour le **développement uniquement**. Ne jamais utiliser en production !

#### 1.2 Vérifier que Vault est actif

```bash
docker ps | grep vault-dev
```

Sortie attendue:

```
CONTAINER ID   IMAGE              COMMAND                  STATUS          PORTS
abc123def456   hashicorp/vault    "docker-entrypoint.s…"   Up 2 minutes    0.0.0.0:8200->8200/tcp
```

### Option 2: Installation native

#### 2.1 Installation sur Ubuntu/Debian

```bash
# Ajouter la clé GPG HashiCorp
wget -O- https://apt.releases.hashicorp.com/gpg | \
  sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg

# Ajouter le repository
echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] \
  https://apt.releases.hashicorp.com $(lsb_release -cs) main" | \
  sudo tee /etc/apt/sources.list.d/hashicorp.list

# Installer Vault
sudo apt update && sudo apt install vault -y

# Vérifier l'installation
vault --version
```

#### 2.2 Démarrer Vault en mode dev

```bash
vault server -dev -dev-root-token-id="dev-root-token"
```

**Note**: Laissez cette commande tourner dans un terminal dédié.

---

## Configuration initiale

### 1. Configurer les variables d'environnement

```bash
export VAULT_ADDR='http://127.0.0.1:8200'
export VAULT_TOKEN='dev-root-token'
```

**💡 Astuce**: Ajoutez ces lignes à votre `~/.bashrc` ou `~/.zshrc` pour les rendre permanentes.

### 2. Vérifier le statut de Vault

```bash
vault status
```

Sortie attendue:

```
Key             Value
---             -----
Seal Type       shamir
Initialized     true
Sealed          false
Storage Type    inmem
Version         1.21.2
```

### 3. Créer la policy SecuBot

La policy définit les permissions d'accès aux secrets.

```bash
vault policy write secubot-policy - <<EOF
# SecuBot Policy - Accès restrictif aux secrets

# Permettre la lecture des clés API SecuBot uniquement
path "secret/data/secubot/*" {
  capabilities = ["read"]
}

# Permettre de lister les secrets SecuBot
path "secret/metadata/secubot/*" {
  capabilities = ["list"]
}

# Interdire tout autre accès
# (implicite - tout ce qui n'est pas explicitement autorisé est interdit)
EOF
```

### 4. Vérifier la policy

```bash
vault policy read secubot-policy
```

---

## Configuration SecuBot

### 1. Stocker la clé API Anthropic

```bash
# Remplacer sk-ant-api03-... par votre vraie clé
vault kv put secret/secubot/api-keys \
  anthropic_api_key="sk-ant-api03-votre-clé-ici"
```

### 2. Vérifier que le secret est stocké

```bash
vault kv get secret/secubot/api-keys
```

Sortie attendue:

```
========== Data ==========
Key                  Value
---                  -----
anthropic_api_key    sk-ant-api03-...
```

### 3. Créer un token applicatif

Ce token aura accès uniquement aux secrets SecuBot (lecture seule).

```bash
vault token create \
  -policy="secubot-policy" \
  -ttl=720h \
  -display-name="secubot-app"
```

Sortie:

```
Key                  Value
---                  -----
token                hvs.CAESIF...
token_duration       720h
token_policies       ["default" "secubot-policy"]
```

**📝 Important**: Copiez le token généré, vous en aurez besoin.

### 4. Tester le token

```bash
# Utiliser le nouveau token
export VAULT_TOKEN='hvs.CAESIF...'  # Token généré ci-dessus

# Tester la lecture
vault kv get secret/secubot/api-keys
# ✅ Devrait fonctionner

# Tester l'écriture (doit échouer)
vault kv put secret/secubot/api-keys test_key="test"
# ❌ Devrait retourner "permission denied"
```

### 5. Configurer SecuBot

Modifiez le fichier `.env` :

```bash
# Vault Configuration
VAULT_ADDR=http://127.0.0.1:8200
VAULT_TOKEN=hvs.CAESIF...  # Token applicatif créé à l'étape 3
USE_VAULT=true
```

### 6. Tester l'intégration

```bash
# Depuis le répertoire SecuBot
source venv/bin/activate
cd src
python -c "from config import config; print(config.get_vault_status())"
```

Sortie attendue:

```python
{
  'status': 'healthy',
  'vault_addr': 'http://127.0.0.1:8200',
  'authenticated': True,
  'initialized': True,
  'sealed': False,
  'version': '1.21.2'
}
```

---

## Gestion des secrets

### Ajouter un nouveau secret

```bash
vault kv put secret/secubot/api-keys \
  anthropic_api_key="nouvelle-clé" \
  openai_api_key="sk-..." \
  autre_secret="valeur"
```

### Lire un secret spécifique

```bash
# Tout le secret
vault kv get secret/secubot/api-keys

# Une clé spécifique
vault kv get -field=anthropic_api_key secret/secubot/api-keys
```

### Mettre à jour un secret

```bash
vault kv put secret/secubot/api-keys \
  anthropic_api_key="nouvelle-valeur"
```

**⚠️ Attention**: En KV v2, cela créera une nouvelle version. L'ancienne version est conservée.

### Voir l'historique des versions

```bash
vault kv metadata get secret/secubot/api-keys
```

### Récupérer une ancienne version

```bash
vault kv get -version=1 secret/secubot/api-keys
```

### Supprimer un secret

```bash
# Suppression soft (récupérable)
vault kv delete secret/secubot/api-keys

# Suppression définitive
vault kv destroy -versions=1,2 secret/secubot/api-keys
```

---

## Sécurité et bonnes pratiques

### ✅ Bonnes pratiques

1. **Ne jamais partager le root token**
   - Utilisez toujours des tokens avec policies restrictives
   - Le root token ne doit être utilisé que pour la configuration initiale

2. **Rotation des tokens**

   ```bash
   # Créer un nouveau token avant expiration
   vault token create -policy="secubot-policy" -ttl=720h

   # Révoquer l'ancien token
   vault token revoke <ancien-token>
   ```

3. **Audit logging** (production)

   ```bash
   vault audit enable file file_path=/var/log/vault_audit.log
   ```

4. **Backup des secrets** (production)

   ```bash
   vault operator raft snapshot save backup.snap
   ```

5. **Principe du moindre privilège**
   - Créez une policy par application
   - Limitez les capabilities au strict nécessaire

### ❌ À éviter

- ❌ Utiliser le root token en production
- ❌ Stocker le token Vault dans Git
- ❌ Donner des permissions "write" si non nécessaire
- ❌ Utiliser le mode dev en production
- ❌ Désactiver TLS en production

---

## Dépannage

### Problème: "connection refused"

```bash
# Vérifier que Vault tourne
docker ps | grep vault-dev

# Vérifier les logs
docker logs vault-dev
```

**Solution**: Relancer le container

```bash
docker start vault-dev
```

### Problème: "permission denied"

```bash
# Vérifier le token
vault token lookup

# Vérifier la policy
vault policy read secubot-policy
```

**Solution**: Recréer un token avec la bonne policy

### Problème: "bad token"

Le token a probablement expiré.

**Solution**:

```bash
# Utiliser le root token
export VAULT_TOKEN='dev-root-token'

# Créer un nouveau token applicatif
vault token create -policy="secubot-policy" -ttl=720h
```

### Problème: Secret non trouvé

```bash
# Lister tous les secrets
vault kv list secret/

# Vérifier le chemin exact
vault kv get secret/secubot/api-keys
```

### Mode dev: Perte des données au redémarrage

Le mode dev utilise un stockage en mémoire (`inmem`). Toutes les données sont perdues au redémarrage du container.

**Solution pour développement persistant**:

```bash
# Utiliser un volume Docker
docker run -d --name vault-dev \
  --cap-add=IPC_LOCK \
  -p 8200:8200 \
  -v vault-data:/vault/file \
  -e 'VAULT_DEV_ROOT_TOKEN_ID=dev-root-token' \
  hashicorp/vault
```

---

## Production

### Configuration recommandée

Pour un environnement de production, **ne jamais** utiliser le mode dev.

#### 1. Configuration Vault production

Créer `/etc/vault/config.hcl`:

```hcl
storage "raft" {
  path    = "/opt/vault/data"
  node_id = "vault-1"
}

listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_cert_file = "/etc/vault/tls/vault.crt"
  tls_key_file  = "/etc/vault/tls/vault.key"
}

api_addr = "https://vault.example.com:8200"
cluster_addr = "https://vault.example.com:8201"
ui = true
```

#### 2. Initialisation

```bash
# Initialiser Vault
vault operator init

# Unsealer avec les clés générées
vault operator unseal <key-1>
vault operator unseal <key-2>
vault operator unseal <key-3>
```

#### 3. Configuration TLS

Toujours utiliser HTTPS en production:

```bash
VAULT_ADDR=https://vault.example.com:8200
```

#### 4. Haute disponibilité

Utiliser au moins 3 nœuds Vault en mode cluster:

```
vault-1 (Leader)
vault-2 (Follower)
vault-3 (Follower)
```

---

## Ressources

- [Documentation officielle Vault](https://www.vaultproject.io/docs)
- [Vault Policies Guide](https://www.vaultproject.io/docs/concepts/policies)
- [Production Hardening](https://learn.hashicorp.com/tutorials/vault/production-hardening)
- [Vault API Documentation](https://www.vaultproject.io/api-docs)

---

## Support

Pour toute question sur la configuration Vault dans SecuBot:

- Ouvrir une [issue GitHub](https://github.com/wngonkou/SecuBot/issues)
- Consulter le [README principal](../README.md)

---

**📅 Dernière mise à jour**: 2026-01-17
**✍️ Auteur**: William Ngonkou
