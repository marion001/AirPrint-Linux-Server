#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build & install open-source carps-cups (ondrej-zary/carps-cups, GPL-2.0)
# for legacy Canon CARPS laser printers (MF3110, MF3220, MF3240, MF5630/5650/5730/5750/5770, D320/D340...)
set -euo pipefail

if [[ -x /usr/lib/cups/filter/rastertocarps ]] && find /usr/share/cups/model -iname '*carps*' 2>/dev/null | grep -q .; then
  echo "carps-cups already installed — skipping rebuild."
  exit 0
fi

export DEBIAN_FRONTEND=noninteractive
apt-get install -y git build-essential libcups2-dev libcupsimage2-dev cups-ppdc || \
  apt-get install -y git build-essential libcups2-dev cups-ppdc

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git clone --depth 1 https://github.com/ondrej-zary/carps-cups.git "$TMP/carps-cups"
cd "$TMP/carps-cups"

make -j"$(nproc)"
install -Dm755 rastertocarps /usr/lib/cups/filter/rastertocarps

mkdir -p /usr/share/cups/model/carps
find . -type f -name '*.ppd' -exec cp -f {} /usr/share/cups/model/carps/ \;
find . -type f -name '*.drv' -exec ppdc -d /usr/share/cups/model/carps {} \; 2>/dev/null || true

systemctl restart cups 2>/dev/null || true
echo "Built & installed carps-cups successfully!"
