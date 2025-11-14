FROM python:3.13-slim

WORKDIR /app

RUN pip install --no-cache-dir pdm

COPY pyproject.toml pdm.lock /app/

RUN pdm install --prod --no-lock --no-editable

COPY ./src /app/src

EXPOSE 8000