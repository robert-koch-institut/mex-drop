# syntax=docker/dockerfile:1@sha256:4edf897a3ffa55b89f906fc8cc78afdb3f1834cc9c7083565e611a8a7d5fe99e

FROM python:3.15@sha256:46837ed3105db0029b6d656816185c6258e3b39690532fb782428e0a5fd76182 AS builder

WORKDIR /build

ENV PIP_DISABLE_PIP_VERSION_CHECK=on
ENV PIP_NO_INPUT=on
ENV PIP_PREFER_BINARY=on
ENV PIP_PROGRESS_BAR=off

COPY . .

RUN pip install --no-cache-dir -r requirements.txt
RUN uv export --no-dev --no-editable | uv pip install --system --no-deps -r -

# pre-build the frontend for serving on `/` and on `/drop/`
RUN install-frontend
RUN MEX_DROP_CLIENT_DIR="/build/dist" MEX_DROP_BASE_HREF="/"      build-frontend
RUN MEX_DROP_CLIENT_DIR="/build/dist" MEX_DROP_BASE_HREF="/drop/" build-frontend

FROM python:3.15-slim@sha256:65a65fc7b30b06cb6df4930fd4650697cb23f4c2698ab81fc87e4b031bc36928

LABEL org.opencontainers.image.authors="mex@rki.de"
LABEL org.opencontainers.image.description="Data upload and download service for the MEx project."
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.url="https://github.com/robert-koch-institut/mex-drop"
LABEL org.opencontainers.image.vendor="robert-koch-institut"

ENV PYTHONUNBUFFERED=1
ENV PYTHONOPTIMIZE=1

ENV MEX_DROP_CLIENT_DIR="/app/dist"
ENV MEX_DROP_HOST="0.0.0.0"
ENV MEX_DROP_BASE_HREF="/"

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.15/site-packages /usr/local/lib/python3.15/site-packages
COPY --from=builder /usr/local/bin/drop /usr/local/bin/drop
COPY --from=builder --chown=10001 /build/dist /app/dist

RUN chown 10001 /app

# create the drop directory in the image, so that a volume mounted here
# inherits its ownership instead of being created as root
RUN mkdir --parents /app/data && chown 10001 /app/data

USER 10001

EXPOSE 8020

ENTRYPOINT [ "drop" ]
