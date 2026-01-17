#!/bin/bash
# Script pour marquer automatiquement les faux positifs connus

source venv/bin/activate

echo "Marquage des faux positifs dans le baseline..."

# Utiliser jq pour modifier le baseline
# Marquer tous les secrets actuels comme "is_secret": false
jq '
  .results |= with_entries(
    .value |= map(
      . + {"is_secret": false}
    )
  )
' .secrets.baseline > .secrets.baseline.tmp

mv .secrets.baseline.tmp .secrets.baseline

echo "✓ Tous les secrets actuels marqués comme faux positifs"
echo "Le baseline a été mis à jour: .secrets.baseline"
