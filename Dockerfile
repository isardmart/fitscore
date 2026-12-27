FROM node:22-slim AS web
WORKDIR /web
COPY web/package*.json ./
RUN npm ci
COPY web ./
RUN npm run build

FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml ./
COPY fitscore ./fitscore
COPY samples ./samples
RUN pip install --no-cache-dir -e .
COPY --from=web /web/dist ./web/dist
USER nobody
CMD ["uvicorn", "fitscore.api:app", "--host", "0.0.0.0", "--port", "8000"]
