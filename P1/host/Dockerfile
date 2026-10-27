FROM alpine:3.22

RUN apk add --no-cache \
    busybox \
    iproute2 \
    iputils \
    tcpdump \
    curl

# GNS3 attaches its telnet console to PID 1 using an interactive TTY.
CMD ["/bin/sh"]
