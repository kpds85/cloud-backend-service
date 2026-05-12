#!/bin/bash
set -e

# Inputs from pipeline
ENV=$1
VERSION=$2

IAC_REPO_URL="https://oauth2:${IAC_ACCESS_TOKEN}@${CI_PROJECT_URL#https://}.git"

# 1. Clone IaC Repo
git clone $IAC_REPO_URL iac-tmp
cd iac-tmp
# DEBUG: List all files to verify the path in your logs
echo "--- Current File Structure ---"
find . -maxdepth 4 -not -path '*/.*'
echo "------------------------------"

# 2. Update JSON
# Make sure this path exactly matches what you see in the DEBUG output above
FILE_PATH="IAC_template/environments/${ENV}/versions.auto.tfvars.json"

if [ ! -f "$FILE_PATH" ]; then
    echo "ERROR: File $FILE_PATH not found!"
    exit 1
fi
# 2. Update JSON using jq (Assumes file is in environments/<env>/ folder)
FILE_PATH="IAC_template/environments/${ENV}/versions.auto.tfvars.json"
jq --arg ver "$VERSION" '.lambda_service_versions["lambda-api-1"] = $ver' $FILE_PATH > tmp.json && mv tmp.json $FILE_PATH

# 3. Commit and Push
git config user.email "app-pipeline@gitlab.com"
git config user.name "App Pipeline"
git add $FILE_PATH
git commit -m "chore($ENV): update lambda-api-1 to $VERSION"
git push origin -o ci.skip HEAD:develop # Push to the branch that triggers your IaC
