FROM debian:trixie-slim

ENV DEBIAN_FRONTEND=noninteractive \
    AIRPRINT_HOST=0.0.0.0 \
    AIRPRINT_PORT=8088

RUN apt-get update && apt-get install -y --no-install-recommends \
      cups cups-bsd cups-filters cups-client \
      avahi-daemon dbus usbutils python3 python3-pil ca-certificates \
      sane-utils libsane1 sane-airscan \
      printer-driver-brlaser printer-driver-gutenprint \
      printer-driver-splix printer-driver-foo2zjs \
      printer-driver-hpijs printer-driver-escpr \
      printer-driver-ptouch printer-driver-dymo \
      git build-essential autoconf automake libcups2-dev cups-ppdc \
    && git clone --depth 1 --branch val https://github.com/ValdikSS/captdriver.git /tmp/captdriver \
    && cd /tmp/captdriver && autoreconf -fi && ./configure --prefix=/usr && make -j"$(nproc)" \
    && (make ppd || true) \
    && install -Dm755 src/rastertocapt /usr/lib/cups/filter/rastertocapt \
    && mkdir -p /usr/share/cups/model/captdriver \
    && find . -type f -name '*.ppd' -exec cp -f {} /usr/share/cups/model/captdriver/ \; \
    && find src -type f -name '*.drv' -exec ppdc -d /usr/share/cups/model/captdriver {} \; \
    && rm -rf /tmp/captdriver \
    && git clone --depth 1 https://github.com/ondrej-zary/carps-cups.git /tmp/carps-cups \
    && cd /tmp/carps-cups && make -j"$(nproc)" \
    && install -Dm755 rastertocarps /usr/lib/cups/filter/rastertocarps \
    && mkdir -p /usr/share/cups/model/carps \
    && find . -type f -name '*.ppd' -exec cp -f {} /usr/share/cups/model/carps/ \; \
    && (find . -type f -name '*.drv' -exec ppdc -d /usr/share/cups/model/carps {} \; || true) \
    && rm -rf /tmp/carps-cups \
    && apt-get purge -y git build-essential autoconf automake libcups2-dev \
    && apt-get autoremove -y && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/airprint-linux
COPY app ./app
COPY scripts ./scripts
COPY VERSION ./VERSION
COPY docker/entrypoint.sh /entrypoint.sh
RUN mkdir -p /var/lib/airprint-linux/scans \
    && chmod +x /entrypoint.sh /opt/airprint-linux/app/*.py /opt/airprint-linux/scripts/*.sh /opt/airprint-linux/scripts/*.py

EXPOSE 631 8088
ENTRYPOINT ["/entrypoint.sh"]
