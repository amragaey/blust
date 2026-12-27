# Build from the repository root: docker build -f examples/server/Dockerfile -t blust-server .
FROM ubuntu:24.04 AS build
ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl clang git
RUN set -eu; \
    case "${TARGETARCH:-$(dpkg --print-architecture)}" in \
      arm64) arch=arm64;  sum=68a0dd09f4386ee8a39c4120857e015fc94afa1830ca98341bb7a0fb294b2249 ;; \
      *)     arch=x86_64; sum=0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84 ;; \
    esac; \
    curl -sSfLo /tmp/blood.tar.gz "https://github.com/anomalyco/blood/releases/download/v0.0.25/blood-0.0.25-linux-$arch.tar.gz"; \
    echo "$sum  /tmp/blood.tar.gz" | sha256sum -c -; \
    mkdir /opt/blood && tar -xzf /tmp/blood.tar.gz -C /opt/blood
ENV PATH=/opt/blood:$PATH BLOOD_TOOLCHAIN=local
COPY . /src
WORKDIR /src
RUN blood pkg fetch && blood build --release server.main -o /server

FROM ubuntu:24.04
COPY --from=build /server /server
USER nobody
EXPOSE 8080
ENTRYPOINT ["/server"]
