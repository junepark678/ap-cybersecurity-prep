FROM python:3.12-slim-bookworm@sha256:1475c4f5b6bcb7d35e57661d6f5d7429ec4041275633c15f2b49350ac898276d

RUN sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources \
 && apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      pandoc=2.17.1.1-2~deb12u1 texlive-luatex=2022.20230122-3 \
      texlive-latex-recommended=2022.20230122-3 texlive-pictures=2022.20230122-3 \
      librsvg2-bin fontconfig poppler-utils \
 && apt-get clean \
 && pip install --no-cache-dir uv==0.11.29

ENV UV_PROJECT_ENVIRONMENT=/tmp/venv UV_PYTHON_DOWNLOADS=never
WORKDIR /src
