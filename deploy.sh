#!/bin/bash

RELEASE_NAME="webapp"
NAMESPACE="gmezgs"
CHART_PATH="./helm/gmezgsHW"

if ! command -v helm &> /dev/null; then
  echo "A Helm nincs telepítve"
  exit 1
fi

helm upgrade --install "$RELEASE_NAME" "$CHART_PATH" \
  --namespace "$NAMESPACE" \
  --create-namespace

echo ""
helm status "$RELEASE_NAME" -n "$NAMESPACE"