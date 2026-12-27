# Build from the repository root: docker build -f examples/server/Dockerfile -t blust-server .
FROM ubuntu:24.04 AS build
ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl clang git
RUN set -eu; \
    case "${TARGETARCH:-$(dpkg --print-architecture)}" in \
      arm64) arch=arm64;  sum=d91624e00ac7560d213b17b6e0e44bd147710971a15a4fbd6985bf6efb506d7e ;; \
      *)     arch=x86_64; sum=22bc7b4896607dfc0d69dab91db54416b94367b81646e77d12054f682866ec9a ;; \
    esac; \
    curl -sSfLo /tmp/blood.tar.gz "https://github.com/anomalyco/blood/releases/download/v0.0.23/blood-0.0.23-linux-$arch.tar.gz"; \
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
