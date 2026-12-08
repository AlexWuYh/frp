#!/usr/bin/env bash
set -euo pipefail

# Resolve once so all four images are built from the same upstream release.
release=$(gh api repos/fatedier/frp/releases/latest)
latest=$(jq -er '.tag_name' <<< "$release")
latest=${latest#v}
requested=${FRP_VERSION_INPUT:-}
if [[ -z "$requested" && "${GITHUB_REF:-}" == refs/tags/* ]]; then
  requested=${GITHUB_REF#refs/tags/}
fi
version=${requested:-$latest}
version=${version#v}

if [[ ! "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ || ! "$latest" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "::error::Expected a stable upstream version such as 0.72.0 or v0.72.0"
  exit 1
fi

go_mod=$(curl --fail --silent --show-error --location --retry 3 \
  "https://raw.githubusercontent.com/fatedier/frp/v${version}/go.mod")
go_version=$(awk '$1 == "go" { split($2, v, "."); print v[1] "." v[2]; exit }' <<< "$go_mod")
if [[ ! "$go_version" =~ ^[0-9]+\.[0-9]+$ ]]; then
  echo "::error::Unable to determine the Go version from upstream go.mod"
  exit 1
fi

moving_tags=false
if [[ "$version" == "$latest" ]]; then
  moving_tags=true
fi
publish=false
if [[ "${GITHUB_EVENT_NAME:-}" != pull_request && \
      ( "${GITHUB_REF:-}" == "refs/heads/${DEFAULT_BRANCH:-main}" || "${GITHUB_REF:-}" == refs/tags/* ) ]]; then
  publish=true
fi

{
  echo "version=$version"
  echo "minor=${version%.*}"
  echo "go_version=$go_version"
  echo "moving_tags=$moving_tags"
  echo "publish=$publish"
} >> "${GITHUB_OUTPUT:?GITHUB_OUTPUT is required}"

echo "Upstream frp v${version}; Go ${go_version}; publish=${publish}; update stable aliases=${moving_tags}"
