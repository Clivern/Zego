FROM node:22-slim AS web

WORKDIR /src/web

COPY web/package.json ./
RUN npm install

COPY web/ ./
RUN npm run build

FROM python:3.13-slim

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

RUN mkdir -p /app/storage/db

COPY alembic.ini entry.sh ./
RUN chmod +x entry.sh
COPY app ./app
COPY --from=web /src/web/dist ./web/dist

EXPOSE 8000

CMD ["./entry.sh"]
