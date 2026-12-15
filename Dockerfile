FROM docker.io/library/python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

FROM base AS builder
RUN python -m pip install --no-cache-dir poetry==1.8.5 \
    && python -m venv /opt/venv
ENV VIRTUAL_ENV=/opt/venv PATH="/opt/venv/bin:$PATH"
WORKDIR /build
COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-root --sync --no-interaction --no-ansi

FROM base AS runtime
ENV PATH="/opt/venv/bin:$PATH" DJANGO_SETTINGS_MODULE=todolist.settings.production
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --no-create-home app \
    && mkdir /data && chown app:app /data
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY manage.py ./
COPY tasks ./tasks
COPY users ./users
COPY todolist ./todolist
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "todolist.asgi:application", "--host", "0.0.0.0", "--port", "8000"]
