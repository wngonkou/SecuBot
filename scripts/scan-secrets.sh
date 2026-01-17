#!/bin/bash
# Script pour scanner les secrets avec detect-secrets

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=================================${NC}"
echo -e "${BLUE}SecuBot - Secret Detection Scan${NC}"
echo -e "${BLUE}=================================${NC}"
echo ""

# Vérifier si detect-secrets est installé
if ! command -v detect-secrets &> /dev/null; then
    echo -e "${YELLOW}detect-secrets n'est pas installé${NC}"
    echo "Installation: pip install detect-secrets"
    exit 1
fi

# Mode d'utilisation
MODE=${1:-scan}

case $MODE in
    init)
        echo -e "${YELLOW}→ Initialisation du baseline${NC}"
        detect-secrets scan --baseline .secrets.baseline
        echo -e "${GREEN}✓ Baseline créé: .secrets.baseline${NC}"
        ;;

    scan)
        echo -e "${YELLOW}→ Scan des secrets${NC}"
        if [ ! -f .secrets.baseline ]; then
            echo -e "${RED}Baseline manquant. Exécutez: $0 init${NC}"
            exit 1
        fi

        # Scanner les nouveaux secrets
        detect-secrets scan --baseline .secrets.baseline

        # Comparer avec le baseline
        echo ""
        echo -e "${YELLOW}→ Comparaison avec le baseline${NC}"
        if detect-secrets audit .secrets.baseline --report --only-real-secrets 2>&1 | grep -q "No secrets were detected"; then
            echo -e "${GREEN}✓ Aucun nouveau secret détecté${NC}"
            exit 0
        else
            echo -e "${RED}✗ Nouveaux secrets détectés!${NC}"
            echo ""
            echo "Exécutez pour auditer: $0 audit"
            exit 1
        fi
        ;;

    audit)
        echo -e "${YELLOW}→ Audit interactif des secrets${NC}"
        if [ ! -f .secrets.baseline ]; then
            echo -e "${RED}Baseline manquant. Exécutez: $0 init${NC}"
            exit 1
        fi

        detect-secrets audit .secrets.baseline
        echo ""
        echo -e "${GREEN}✓ Audit terminé${NC}"
        ;;

    update)
        echo -e "${YELLOW}→ Mise à jour du baseline${NC}"

        # Sauvegarder l'ancien baseline
        if [ -f .secrets.baseline ]; then
            cp .secrets.baseline .secrets.baseline.backup
            echo -e "${BLUE}Backup créé: .secrets.baseline.backup${NC}"
        fi

        # Régénérer le baseline
        detect-secrets scan --baseline .secrets.baseline

        echo -e "${GREEN}✓ Baseline mis à jour${NC}"
        echo ""
        echo -e "${YELLOW}Veuillez auditer les nouveaux secrets:${NC}"
        echo "  $0 audit"
        ;;

    verify)
        echo -e "${YELLOW}→ Vérification des secrets détectés${NC}"
        if [ ! -f .secrets.baseline ]; then
            echo -e "${RED}Baseline manquant. Exécutez: $0 init${NC}"
            exit 1
        fi

        # Vérifier avec les plugins en ligne
        detect-secrets audit .secrets.baseline --report --only-real-secrets
        ;;

    stats)
        echo -e "${YELLOW}→ Statistiques du baseline${NC}"
        if [ ! -f .secrets.baseline ]; then
            echo -e "${RED}Baseline manquant${NC}"
            exit 1
        fi

        echo ""
        echo "Plugins utilisés:"
        jq -r '.plugins_used[].name' .secrets.baseline | sort

        echo ""
        echo "Fichiers avec secrets potentiels:"
        jq -r '.results | keys[]' .secrets.baseline

        echo ""
        echo "Nombre total de secrets marqués:"
        jq '[.results | to_entries[] | .value[]] | length' .secrets.baseline

        echo ""
        echo "Secrets par fichier:"
        jq -r '.results | to_entries[] | "\(.key): \(.value | length) secret(s)"' .secrets.baseline
        ;;

    clean)
        echo -e "${YELLOW}→ Nettoyage des fichiers temporaires${NC}"
        rm -f .secrets.baseline.backup
        echo -e "${GREEN}✓ Nettoyage terminé${NC}"
        ;;

    help|*)
        echo "Usage: $0 [COMMAND]"
        echo ""
        echo "Commands:"
        echo "  init       Initialiser le baseline"
        echo "  scan       Scanner les nouveaux secrets (défaut)"
        echo "  audit      Auditer interactivement les secrets"
        echo "  update     Mettre à jour le baseline"
        echo "  verify     Vérifier les secrets avec plugins en ligne"
        echo "  stats      Afficher les statistiques du baseline"
        echo "  clean      Nettoyer les fichiers temporaires"
        echo "  help       Afficher cette aide"
        echo ""
        echo "Exemples:"
        echo "  $0 init          # Premier scan, créer le baseline"
        echo "  $0 scan          # Scanner les nouveaux secrets"
        echo "  $0 audit         # Auditer et marquer vrais/faux positifs"
        echo "  $0 update        # Mettre à jour après ajout de fichiers"
        ;;
esac
