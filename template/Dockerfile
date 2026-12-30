# docker build -t app . && docker run -p 8080:8080 app
FROM ubuntu:24.04 AS build
ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl clang git
RUN set -eu; \
    case "${TARGETARCH:-$(dpkg --print-architecture)}" in \
      arm64) arch=arm64;  sum=ad4bcbe4fe12e65ca046b0d20f3ee0da6071c7149c9a466cf1626da9133971a8 ;; \
      *)     arch=x86_64; sum=cf8ed8424b7a6bf28425c3464ba9f4d4c005bd0a3c424a14df612ece0e28878a ;; \
    esac; \
    curl -sSfLo /tmp/blood.tar.gz "https://github.com/anomalyco/blood/releases/download/v0.0.27/blood-0.0.27-linux-$arch.tar.gz"; \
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
