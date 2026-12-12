FROM debian:trixie-slim

ENV DEBIAN_FRONTEND=noninteractive \
    AIRPRINT_HOST=0.0.0.0 \
    AIRPRINT_PORT=8088

RUN apt-get update && apt-get install -y --no-install-recommends \
      cups cups-bsd cups-filters cups-client \
      avahi-daemon dbus usbutils python3 ca-certificates \
      printer-driver-brlaser printer-driver-gutenprint \
      printer-driver-splix printer-driver-foo2zjs \
      printer-driver-hpijs printer-driver-escpr \
      printer-driver-ptouch printer-driver-dymo \
      git build-essential autoconf automake libcups2-dev cups-ppdc \
    && git clone --depth 1 https://github.com/mounaiban/captdriver.git /tmp/captdriver \
    && cd /tmp/captdriver && autoreconf -fi && ./configure --prefix=/usr && make -j"$(nproc)" \
    && install -Dm755 src/rastertocapt /usr/lib/cups/filter/rastertocapt \
    && mkdir -p /usr/share/cups/model/captdriver \
    && (cp -f ppd/*.ppd /usr/share/cups/model/captdriver/ 2>/dev/null || true) \
    && (ppdc -d /usr/share/cups/model/captdriver ppd/*.drv 2>/dev/null || true) \
    && rm -rf /tmp/captdriver \
    && apt-get purge -y git build-essential autoconf automake libcups2-dev \
    && apt-get autoremove -y && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/airprint-linux
COPY app ./app
COPY scripts ./scripts
COPY VERSION ./VERSION
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh /opt/airprint-linux/app/*.py /opt/airprint-linux/scripts/*.sh

EXPOSE 631 8088
ENTRYPOINT ["/entrypoint.sh"]
