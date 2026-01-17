"""
Vault Manager - Gestion sécurisée des secrets avec HashiCorp Vault
"""

import os
from typing import Optional, Dict, Any
import hvac
from hvac.exceptions import VaultError
import structlog

logger = structlog.get_logger()


class VaultManager:
    """
    Gestionnaire de secrets HashiCorp Vault

    Permet de récupérer les secrets de manière sécurisée depuis Vault
    avec fallback sur les variables d'environnement.
    """

    def __init__(
        self,
        vault_addr: Optional[str] = None,
        vault_token: Optional[str] = None,
        mount_point: str = "secret"
    ):
        """
        Initialise le gestionnaire Vault

        Args:
            vault_addr: Adresse du serveur Vault (default: env VAULT_ADDR)
            vault_token: Token d'authentification (default: env VAULT_TOKEN)
            mount_point: Point de montage KV (default: "secret")
        """
        self.vault_addr = vault_addr or os.getenv("VAULT_ADDR", "http://127.0.0.1:8200")
        self.vault_token = vault_token or os.getenv("VAULT_TOKEN")
        self.mount_point = mount_point
        self.client: Optional[hvac.Client] = None
        self._connected = False

        if self.vault_token:
            self._connect()

    def _connect(self) -> bool:
        """
        Établit la connexion avec Vault

        Returns:
            True si la connexion est établie, False sinon
        """
        try:
            self.client = hvac.Client(
                url=self.vault_addr,
                token=self.vault_token
            )

            if self.client.is_authenticated():
                self._connected = True
                logger.info(
                    "Connexion Vault établie",
                    vault_addr=self.vault_addr
                )
                return True
            else:
                logger.warning("Token Vault invalide ou expiré")
                self._connected = False
                return False

        except VaultError as e:
            logger.error("Erreur de connexion Vault", error=str(e))
            self._connected = False
            return False
        except Exception as e:
            logger.error("Erreur inattendue lors de la connexion Vault", error=str(e))
            self._connected = False
            return False

    def is_connected(self) -> bool:
        """Vérifie si la connexion Vault est active"""
        return self._connected and self.client is not None

    def get_secret(
        self,
        path: str,
        key: Optional[str] = None
    ) -> Optional[Dict[str, Any] | str]:
        """
        Récupère un secret depuis Vault

        Args:
            path: Chemin du secret (ex: "secubot/api-keys")
            key: Clé spécifique à récupérer (optionnel)

        Returns:
            Le secret complet (dict) ou la valeur d'une clé spécifique (str)
            None si le secret n'existe pas ou en cas d'erreur
        """
        if not self.is_connected():
            logger.warning("Vault non connecté, impossible de récupérer le secret")
            return None

        try:
            # Lecture du secret KV v2
            response = self.client.secrets.kv.v2.read_secret_version(
                path=path,
                mount_point=self.mount_point
            )

            if response and "data" in response and "data" in response["data"]:
                secret_data = response["data"]["data"]

                if key:
                    return secret_data.get(key)
                return secret_data

            return None

        except hvac.exceptions.InvalidPath:
            logger.warning("Secret non trouvé", path=path)
            return None
        except VaultError as e:
            logger.error("Erreur Vault lors de la lecture", path=path, error=str(e))
            return None
        except Exception as e:
            logger.error("Erreur inattendue", path=path, error=str(e))
            return None

    def get_api_key(self, key_name: str = "anthropic_api_key") -> Optional[str]:
        """
        Récupère la clé API depuis Vault

        Args:
            key_name: Nom de la clé API dans Vault

        Returns:
            La clé API ou None si non trouvée
        """
        return self.get_secret("secubot/api-keys", key=key_name)

    def health_check(self) -> Dict[str, Any]:
        """
        Vérifie l'état de santé de Vault

        Returns:
            Dictionnaire avec les informations de santé
        """
        if not self.client:
            return {
                "status": "disconnected",
                "vault_addr": self.vault_addr,
                "authenticated": False
            }

        try:
            health = self.client.sys.read_health_status(method="GET")
            return {
                "status": "healthy" if not health.get("sealed", True) else "sealed",
                "vault_addr": self.vault_addr,
                "authenticated": self.client.is_authenticated(),
                "initialized": health.get("initialized", False),
                "sealed": health.get("sealed", True),
                "version": health.get("version", "unknown")
            }
        except Exception as e:
            return {
                "status": "error",
                "vault_addr": self.vault_addr,
                "authenticated": False,
                "error": str(e)
            }


# Instance globale du gestionnaire Vault
vault_manager: Optional[VaultManager] = None


def get_vault_manager() -> Optional[VaultManager]:
    """
    Retourne l'instance globale du gestionnaire Vault

    Returns:
        Instance VaultManager ou None si USE_VAULT est désactivé
    """
    global vault_manager

    use_vault = os.getenv("USE_VAULT", "false").lower() in ("true", "1", "yes")

    if not use_vault:
        logger.debug("Vault désactivé (USE_VAULT=false)")
        return None

    if vault_manager is None:
        vault_manager = VaultManager()

    return vault_manager


def get_secret_or_env(
    vault_path: str,
    vault_key: str,
    env_var: str,
    default: Optional[str] = None
) -> Optional[str]:
    """
    Récupère un secret depuis Vault ou fallback sur variable d'environnement

    Args:
        vault_path: Chemin dans Vault
        vault_key: Clé dans le secret Vault
        env_var: Variable d'environnement de fallback
        default: Valeur par défaut

    Returns:
        La valeur du secret
    """
    manager = get_vault_manager()

    # Essayer Vault d'abord
    if manager and manager.is_connected():
        secret = manager.get_secret(vault_path, key=vault_key)
        if secret:
            logger.info("Secret récupéré depuis Vault", path=vault_path)
            return secret

    # Fallback sur variable d'environnement
    env_value = os.getenv(env_var, default)
    if env_value:
        logger.info("Secret récupéré depuis variable d'environnement", env_var=env_var)

    return env_value
