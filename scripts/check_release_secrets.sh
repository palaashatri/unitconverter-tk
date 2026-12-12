#!/usr/bin/env bash
set -euo pipefail

# Default: fail when any signing secret is missing.
# --allow-unsigned: never fail; record signed=true|false in $GITHUB_OUTPUT so the
# release can still build, smoke-test, and publish clearly labelled unsigned packages.
allow_unsigned=false
if [[ "${1:-}" == "--allow-unsigned" ]]; then
  allow_unsigned=true
fi

required_secrets=(
  WINDOWS_SIGNING_CERTIFICATE
  WINDOWS_SIGNING_PASSWORD
  APPLE_CERTIFICATE
  APPLE_CERTIFICATE_PASSWORD
  APPLE_ID
  APPLE_APP_SPECIFIC_PASSWORD
  APPLE_TEAM_ID
)
missing_secrets=()

for name in "${required_secrets[@]}"; do
  if [[ -z "${!name:-}" ]]; then
    missing_secrets+=("$name")
  fi
done

if (( ${#missing_secrets[@]} > 0 )); then
  if [[ "$allow_unsigned" == "true" ]]; then
    echo "::warning title=Unsigned release::Missing signing secrets (${missing_secrets[*]}); building unsigned packages."
    [[ -n "${GITHUB_OUTPUT:-}" ]] && echo "signed=false" >> "$GITHUB_OUTPUT"
    exit 0
  fi
  printf 'Missing required signing secrets: %s\n' "${missing_secrets[*]}" >&2
  exit 1
fi

if [[ "$allow_unsigned" == "true" && -n "${GITHUB_OUTPUT:-}" ]]; then
  echo "signed=true" >> "$GITHUB_OUTPUT"
fi
