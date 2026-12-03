# hoverctl in containers. Build context: the repo root (see compose.yaml). Targets:
#   app     cockpit + HTTP API + simulator (bleak, numpy, pillow, ffmpeg)
#   patrol  app + the camera patrols (bounce, dvd, clear, sweep), with CPU torch and the depth
#           model baked in, so it works offline on the drone's Wi-Fi
# Heavy layers come before the code, so editing code only rebuilds the last layers.

FROM python:3.11-slim AS base
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*
# pip's cache is kept between builds (never in the image), so a build that fails on a weak
# connection goes on from the wheels it already has.
ENV PIP_RETRIES=10 PIP_DEFAULT_TIMEOUT=60 PYTHONUNBUFFERED=1
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install "bleak>=0.22" "numpy>=1.26" "pillow>=10"
WORKDIR /app
RUN mkdir -p recordings

FROM base AS app
COPY pyproject.toml README.md LICENSE ./
COPY src src
RUN --mount=type=cache,target=/root/.cache/pip pip install --no-deps .
EXPOSE 8077
CMD ["hoverctl", "sim", "--bind", "0.0.0.0", "--http-port", "8077", "--no-browser", "--room", "4"]

FROM base AS patrol-deps
# CPU-only torch: the default PyPI wheel on Linux pulls about 2 GB of CUDA libraries.
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --index-url https://download.pytorch.org/whl/cpu torch
RUN --mount=type=cache,target=/root/.cache/pip pip install transformers av
ARG DEPTH_MODEL=depth-anything/Depth-Anything-V2-Metric-Indoor-Small-hf
ENV HF_HOME=/opt/hf
RUN python -c "from transformers import AutoImageProcessor as P, AutoModelForDepthEstimation as M; \
P.from_pretrained('${DEPTH_MODEL}'); M.from_pretrained('${DEPTH_MODEL}')"
ENV HF_HUB_OFFLINE=1

FROM patrol-deps AS patrol
COPY pyproject.toml README.md LICENSE ./
COPY src src
RUN --mount=type=cache,target=/root/.cache/pip pip install --no-deps .
CMD ["python", "-m", "hoverctl.patrol.bounce", "--help"]
