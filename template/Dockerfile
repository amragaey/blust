# docker build -t app . && docker run -p 8080:8080 app
FROM ubuntu:24.04 AS build
ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl clang git
RUN set -eu; \
    case "${TARGETARCH:-$(dpkg --print-architecture)}" in \
      arm64) arch=arm64;  sum=db755c912a1de54152ba1cb7bebcc0cf7266356416df4f29e650df3bae96a387 ;; \
      *)     arch=x86_64; sum=634709a5df3dcea0b6922ad6d48c426cfe92987f1457c4a13e678ab4915cf1ab ;; \
    esac; \
    curl -sSfLo /tmp/blood.tar.gz "https://github.com/anomalyco/blood/releases/download/v0.0.30/blood-0.0.30-linux-$arch.tar.gz"; \
    echo "$sum  /tmp/blood.tar.gz" | sha256sum -c -; \
    mkdir /opt/blood && tar -xzf /tmp/blood.tar.gz -C /opt/blood
ENV PATH=/opt/blood:$PATH BLOOD_TOOLCHAIN=local
COPY . /src
WORKDIR /src
RUN blood pkg fetch && blood build --release app.main -o /server

FROM ubuntu:24.04
COPY --from=build /server /server
RUN mkdir /data && chown nobody /data
USER nobody
ENV PORT=8080
EXPOSE 8080
ENTRYPOINT ["/server"]
