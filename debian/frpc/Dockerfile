ARG GOLANG_VERSION=1.26
FROM --platform=$BUILDPLATFORM node:24-trixie-slim AS node

FROM --platform=$BUILDPLATFORM golang:${GOLANG_VERSION}-trixie AS builder

ARG TARGETOS
ARG TARGETARCH
ARG TARGETVARIANT

# Switch to the user
USER root

# Set the workdir
WORKDIR /root

ARG FRP_VERSION=0.72.0
ENV FRP_VERSION=${FRP_VERSION}

COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm

RUN set -eux \
    && ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && apt-get -qqy update  \
    && apt-get -qqy install --no-install-recommends \
    make \
    ca-certificates \
    wget \
    && wget -c https://github.com/fatedier/frp/archive/refs/tags/v${FRP_VERSION}.tar.gz \
    && tar zxvf v${FRP_VERSION}.tar.gz \
    && cd frp-${FRP_VERSION} \
    && make -C web/frps install build \
    && make -C web/frpc install build \
    && if [ "${TARGETARCH}" = arm ]; then export GOARM="${TARGETVARIANT#v}"; fi \
    && CGO_ENABLED=0 GOOS=${TARGETOS} GOARCH=${TARGETARCH} make frpc \
    && cp -rfv bin conf /root/ \
    && apt-get -qqy --purge autoremove \
    && apt-get -qqy clean \
    && rm -rf /var/lib/apt/lists/* \
    && rm -rf /tmp/* \
    && rm -rf /var/tmp/*


FROM debian:trixie
ARG FRP_VERSION=0.72.0

# OCI annotations to image
LABEL org.opencontainers.image.authors="wuuyh" \
    org.opencontainers.image.title="Frpc Image Based On Debian" \
    org.opencontainers.image.description="Docker Images for Frpc On Debian. (i386,amd64,arm32v5,arm32v7,arm64,riscv64,ppc64le,s390x)" \
    org.opencontainers.image.documentation="https://hub.docker.com/r/wuuyh/frpc" \
    org.opencontainers.image.base.name="wuuyh/frpc:debian" \
    org.opencontainers.image.licenses="MIT" \
    org.opencontainers.image.source="https://github.com/wuuyh/frp" \
    org.opencontainers.image.vendor="wuuyh" \
    org.opencontainers.image.version="${FRP_VERSION}" \
    org.opencontainers.image.url="https://github.com/wuuyh/frp"

# Switch to the user
USER root

# Set the workdir
WORKDIR /root

RUN set -eux \
    && apt-get -qqy update \
    && apt-get -qqy install --no-install-recommends \
    ca-certificates \
    gosu \
    && apt-get -qqy clean \
    && rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# keep the docker container running
ARG DEBIAN_FRONTEND=noninteractive \
    KEEPALIVE=0 \
    # The cap_net_bind_service capability in Linux allows a process to bind a socket to Internet domain privileged ports, 
    # which are port numbers less than 1024. 
    CAP_NET_BIND_SERVICE=0 \
    # Ensure the container exec commands handle range of utf8 characters based of
    # default locales in base image (https://github.com/docker-library/docs/tree/master/debian#locales)
    LANG=C.UTF-8\
    UMASK=022 \
    DEBUG=false \
    PGID=0 \
    PUID=0  \
    USER=root \
    WORKDIR=/root 

ENV DEBIAN_FRONTEND=${DEBIAN_FRONTEND} \
    # keep the docker container running
    KEEPALIVE=${KEEPALIVE} \
    # The cap_net_bind_service capability in Linux allows a process to bind a socket to Internet domain privileged ports, 
    # which are port numbers less than 1024. 
    CAP_NET_BIND_SERVICE=${CAP_NET_BIND_SERVICE} \
    # Ensure the container exec commands handle range of utf8 characters based of
    # default locales in base image (https://github.com/docker-library/docs/tree/master/debian#locales)
    LANG=${LANG} \
    UMASK=${UMASK} \
    DEBUG=${DEBUG} \
    PGID=${PGID} \
    PUID=${PUID}  \
    USER=${USER} \
    WORKDIR=${WORKDIR} 

# Create a user with PUID and PGID
RUN if [ "${USER}" != "root" ] && [ ! -d "/home/${USER}" ] && [ "${PUID}" -ne 0 ] && [ "${PGID}" -ne 0 ]; then \
    addgroup --gid ${PGID} ${USER}; \
    adduser --home /home/${USER} --uid ${PUID} --gid ${PGID} --gecos ${USER} --shell /bin/bash --disabled-password ${USER}; \
    # sed -i "/%sudo/c ${USER} ALL=(ALL:ALL) NOPASSWD:ALL" /etc/sudoers; \
    fi

# Enable CAP_NET_BIND_SERVICE
# RUN if [ "${USER}" != "root" ] && [ "${CAP_NET_BIND_SERVICE}" -eq 1 ]; then \
#     # setcap 'cap_net_bind_service=+ep' `which nginx`; \
#     fi

COPY --from=builder /root/bin/frpc /usr/bin/
COPY --from=builder /root/conf/frpc.toml /etc/frp/

COPY entrypoint.d /usr/local/bin/entrypoint.d

COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chmod +x /usr/local/bin/docker-entrypoint.sh \
    && chmod +x /usr/local/bin/entrypoint.d/*

ENTRYPOINT ["docker-entrypoint.sh"]
