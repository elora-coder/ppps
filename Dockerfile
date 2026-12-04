FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY clinic/ ./clinic/
COPY main.py .

RUN useradd --uid 10001 --no-create-home app
USER app

CMD ["python", "main.py"]