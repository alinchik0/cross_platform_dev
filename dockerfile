FROM python:3.11-slim

WORKDIR /app

# Install system dependencies required for psycopg2 and other potential packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Add gunicorn to requirements as per instructions and install all dependencies
RUN echo "gunicorn==21.2.0" >> requirements.txt && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]