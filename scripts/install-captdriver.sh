#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build & install open-source captdriver natively on any Linux architecture (arm64/armhf/amd64)
set -euo pipefail

if [[ -x /usr/lib/cups/filter/rastertocapt ]] && find /usr/share/cups/model -iname '*LBP*2900*.ppd' 2>/dev/null | grep -q .; then
  echo "captdriver đã được cài đặt sẵn — bỏ qua biên dịch lại."
  exit 0
fi

export DEBIAN_FRONTEND=noninteractive
apt-get install -y git build-essential autoconf automake libcups2-dev libcupsimage2-dev cups-ppdc || \
  apt-get install -y git build-essential autoconf automake libcups2-dev cups-ppdc

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git clone --depth 1 https://github.com/mounaiban/captdriver.git "$TMP/captdriver" || \
  git clone --depth 1 https://github.com/agalakhov/captdriver.git "$TMP/captdriver"

cd "$TMP/captdriver"
autoreconf -fi
./configure --prefix=/usr
make -j"$(nproc)"
install -Dm755 src/rastertocapt /usr/lib/cups/filter/rastertocapt

mkdir -p /usr/share/cups/model/captdriver
find . -type f -name '*.ppd' -exec cp -f {} /usr/share/cups/model/captdriver/ \;
find . -type f -name '*.drv' -exec ppdc -d /usr/share/cups/model/captdriver {} \; 2>/dev/null || true

systemctl restart cups || true
echo "Đã biên dịch & cài đặt captdriver thành công!"
