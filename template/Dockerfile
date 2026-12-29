# docker build -t app . && docker run -p 8080:8080 app
FROM ubuntu:24.04 AS build
ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl clang git
RUN set -eu; \
    case "${TARGETARCH:-$(dpkg --print-architecture)}" in \
      arm64) arch=arm64;  sum=5dfb7513c951b806aa32caf6c2bfedefd07e509571634624f5f27062ad219870 ;; \
      *)     arch=x86_64; sum=48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6 ;; \
    esac; \
    curl -sSfLo /tmp/blood.tar.gz "https://github.com/anomalyco/blood/releases/download/v0.0.26/blood-0.0.26-linux-$arch.tar.gz"; \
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
