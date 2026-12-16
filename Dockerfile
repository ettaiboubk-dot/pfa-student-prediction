FROM python:3.12-slim AS build
COPY requirements-api.txt /tmp/
RUN pip install --no-cache-dir --prefix=/install -r /tmp/requirements-api.txt
FROM python:3.12-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=build /install /usr/local
COPY src src
COPY models models
USER 10001
CMD ["uvicorn","src.main:app","--host","0.0.0.0","--port","8000"]
