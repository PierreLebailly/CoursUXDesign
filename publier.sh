#!/bin/bash
# Publie le cours : ajoute tout, fait un commit avec le message donné, pousse sur GitHub.
# Usage : ./publier.sh "v1.1 : correction chapitre 03"

set -e
cd "$(dirname "$0")"

if [ -z "$1" ]; then
  echo "Usage : ./publier.sh \"message du commit\""
  exit 1
fi

git add -A

if git diff --cached --quiet; then
  echo "Rien de nouveau à publier."
  exit 0
fi

git commit -m "$1"
git push origin main

echo "Envoyé. Suivi de la publication : https://github.com/PierreLebailly/CoursUXDesign/actions"
echo "Site : https://pierrelebailly.github.io/CoursUXDesign/"
