FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
COPY wheelhouse /wheelhouse

RUN if [ -n "$(find /wheelhouse -maxdepth 1 -name '*.whl' -print -quit)" ]; then \
        pip install --no-index --find-links=/wheelhouse -r requirements.txt; \
    else \
        pip install -r requirements.txt; \
    fi && \
    rm -rf /wheelhouse

COPY . .

RUN addgroup --system django && \
    adduser --system --ingroup django django && \
    chown -R django:django /app

USER django

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate && gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3 --timeout 60"]
