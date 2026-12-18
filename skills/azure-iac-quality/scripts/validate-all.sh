#!/usr/bin/env bash
# Offline quality gate for Azure Terraform: fmt, validate, tflint, trivy, terraform test.
# Needs no Azure credentials. Usage: validate-all.sh [repo-root]
set -euo pipefail

cd "${1:-.}"
skip_re='/\.terraform/|/\.reference/'

echo "== [1/5] terraform fmt"
terraform fmt -check -recursive . || { echo "FAIL: run 'terraform fmt -recursive .'"; exit 1; }

echo "== [2/5] terraform validate (backend=false)"
find . -type f -name '*.tf' -printf '%h\n' | grep -Ev "$skip_re" | sort -u | while read -r dir; do
  echo "-- $dir"
  (cd "$dir" && terraform init -backend=false -input=false >/dev/null && terraform validate -no-color)
done

echo "== [3/5] tflint"
if command -v tflint >/dev/null 2>&1; then
  tflint --init >/dev/null
  tflint --recursive
else
  echo "SKIP: tflint not installed"
fi

echo "== [4/5] trivy config (MEDIUM+)"
if command -v trivy >/dev/null 2>&1; then
  trivy config --quiet --exit-code 1 --severity MEDIUM,HIGH,CRITICAL --skip-dirs .reference .
else
  echo "SKIP: trivy not installed"
fi

echo "== [5/5] terraform test"
test_dirs=$(find . -name '*.tftest.hcl' -not -path '*/.terraform/*' -printf '%h\n' | sed -E 's#/tests$##' | sort -u)
if [ -n "$test_dirs" ]; then
  while read -r dir; do
    echo "-- $dir"
    (cd "$dir" && terraform init -backend=false -input=false >/dev/null && terraform test)
  done <<<"$test_dirs"
else
  echo "SKIP: no *.tftest.hcl files"
fi

echo "PASS: offline gate"
