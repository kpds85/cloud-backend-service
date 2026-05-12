#!/bin/bash
set -e

ENV=$1
VERSION=$2

IAC_REPO_URL="https://oauth2:${IAC_ACCESS_TOKEN}@gitlab.com/qg2026/fair-template-project.git"

# 1. Clone specifically the 'develop' branch to ensure we are up to date
git clone -b develop "$IAC_REPO_URL" iac-tmp
cd iac-tmp

# 2. Update JSON
FILE_PATH="IAC_template/environments/${ENV}/versions.auto.tfvars.json"
jq --arg ver "$VERSION" '.lambda_service_versions["lambda-api-1"] = $ver' "$FILE_PATH" > tmp.json && mv tmp.json "$FILE_PATH"

# 3. Configure Git
git config user.email "app-pipeline@gitlab.com"
git config user.name "App Pipeline"

# 4. Commit
git add "$FILE_PATH"
git commit -m "chore($ENV): update lambda-api-1 to $VERSION"

# 5. Pull any changes that happened during the run to avoid 'rejected' error
# --rebase keeps the history clean
git pull --rebase origin develop

# 6. Push back to develop
git push origin HEAD:develop
