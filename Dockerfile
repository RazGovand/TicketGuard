FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FLASK_DEBUG=0

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd --create-home ticketguard \
    && chown -R ticketguard:ticketguard /app

USER ticketguard

EXPOSE 5000

CMD ["sh", "-c", "python database.py && exec python -m flask --app app run --host=0.0.0.0 --port=5000"]