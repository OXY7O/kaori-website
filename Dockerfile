# syntax=docker/dockerfile:1.7
FROM node:22.23.5-alpine AS build
WORKDIR /build
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --no-audit --no-fund
COPY astro.config.mjs tsconfig.json .prettierrc.json ./
COPY public ./public
COPY src ./src
# Publish the same exact RC/build identity that populates the runtime OCI version label.
# Static Astro content is immutable; stable promotion reuses the accepted RC digest.
ARG APP_VERSION=0.1.0-dev
ARG APP_BUILD_SHA
ENV PUBLIC_KAORI_WEBSITE_VERSION=${APP_VERSION} \
    PUBLIC_KAORI_WEBSITE_BUILD_SHA=${APP_BUILD_SHA}
RUN npm run check && npm run build && test -s dist/index.html

# Digest-pinned NGINX 1.31.10 on Alpine 3.24; Trivy remains authoritative.
FROM ghcr.io/nginx/nginx-unprivileged:1.31.10-alpine3.24-slim@sha256:fb5a2e7312fbeb24915eae41ed734b0ad0dcb1d58c25fd02087a09f548905c7c AS production
# Temporary explicit Alpine 3.24 security fixes (#340); remove after a
# refreshed upstream digest includes the fixes and passes Container Admission.
USER root
RUN apk add --no-cache --upgrade \
    busybox=1.37.0-r32 busybox-binsh=1.37.0-r32 ssl_client=1.37.0-r32 \
    libcrypto3=3.5.10-r0 libssl3=3.5.10-r0
USER 101:101
ARG APP_BUILD_SHA
ARG APP_VERSION=0.1.0-dev
ARG APP_BUILD_DATE
ARG OCI_SOURCE=https://github.com/OXY7O/kaori-website
LABEL org.opencontainers.image.source="${OCI_SOURCE}" \
      org.opencontainers.image.title="KAORI Website" \
      org.opencontainers.image.description="Static KAORI infrastructure operations product website" \
      org.opencontainers.image.revision="${APP_BUILD_SHA}" \
      org.opencontainers.image.version="${APP_VERSION}" \
      org.opencontainers.image.created="${APP_BUILD_DATE}"
COPY --from=build /build/dist/ /usr/share/nginx/html/
COPY deploy/server/nginx.conf /etc/nginx/conf.d/default.conf
USER 101:101
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=5s --start-period=5s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/healthz || exit 1
