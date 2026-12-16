FROM ubuntu:24.04 AS base
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3 libgomp1 ca-certificates && rm -rf /var/lib/apt/lists/*
ENV PATH="/opt/venv/bin:${PATH}" OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
FROM base AS build
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv && python3 -m venv /opt/venv
COPY requirements-api.txt /tmp/
RUN python -m pip install --timeout 120 --no-cache-dir --upgrade pip && python -m pip install --timeout 120 --no-cache-dir --only-binary=:all: -r /tmp/requirements-api.txt
# Keep packaging tools in the builder only.
FROM build AS stripped
RUN python -m pip check && python -m pip uninstall -y setuptools pip
FROM base AS runtime
COPY --from=stripped /opt/venv /opt/venv
WORKDIR /app
COPY src src
COPY models models
USER 10001
RUN python -c "import sklearn, pandas, bcrypt, jwt, fastapi, pymysql; assert sklearn.__version__ == '1.7.2'"
CMD ["uvicorn","src.main:app","--host","0.0.0.0","--port","8000"]
