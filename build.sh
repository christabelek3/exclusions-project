#!/bin/bash
# Build the Quarto site and (optionally) deploy it to GU Domains.
# Usage: ./build.sh     (run from the repository root)
set -e

# GU Domains (cPanel) account and target folder
GU_USER="dettucvxly"
GU_HOST="cekeocha.georgetown.domains"
GU_DIR="public_html/dsan-5000"

# START FRESH
rm -rf _site

# BUILD WEBSITE
quarto render

# CLEAN UP
find _site -name .DS_Store -delete

# SET CORRECT PERMISSIONS FOR ALL FILES
find _site -type f -exec chmod 644 {} +
find _site -type d -exec chmod 755 {} +

# PUSH WEBSITE TO GU DOMAINS
printf 'Deploy to GU Domains (%s/%s)? (y/n) ' "$GU_HOST" "${GU_DIR#public_html/}"
read answer
if [ "$answer" != "${answer#[Yy]}" ]; then
    ssh "$GU_USER@$GU_HOST" "mkdir -p ~/$GU_DIR"
    rsync -avz --delete _site/ "$GU_USER@$GU_HOST:~/$GU_DIR/"
    echo "Deployed: https://$GU_HOST/${GU_DIR#public_html/}/"
else
    echo "NOT DEPLOYING TO GU DOMAINS"
fi
