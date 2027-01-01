FROM node:22-bookworm-slim AS build
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/backend UD_DATA=/data UD_STATIC=/app/static
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && groupadd --gid 10001 game && useradd --system --uid 10001 --gid 10001 --create-home game && mkdir /data && chown game /data
COPY backend ./backend
COPY workflows ./workflows
COPY modules ./modules
COPY scripts ./scripts
COPY alembic.ini .
COPY migrations ./migrations
COPY --from=build /build/dist ./static
# The app drops root privileges in its entrypoint. Normalize bundled source permissions.
RUN chmod -R a+rX /app/backend /app/migrations /app/scripts /app/modules /app/workflows /app/static && chmod a+r /app/alembic.ini
ENTRYPOINT ["python", "/app/scripts/container_entrypoint.py"]
EXPOSE 8000
CMD ["uvicorn", "ud.main:app", "--host", "0.0.0.0", "--port", "8000"]
