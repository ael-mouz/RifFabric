FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    frr \
    busybox \
    iproute2 \
    iputils-ping \
    tcpdump \
    procps \
    && rm -rf /var/lib/apt/lists/*

COPY daemons /etc/frr/daemons
COPY frr.conf /etc/frr/frr.conf
COPY start.sh /start.sh

RUN chmod +x /start.sh && \
    chown frr:frr /etc/frr/frr.conf && \
    chmod 640 /etc/frr/frr.conf

CMD ["/start.sh"]
