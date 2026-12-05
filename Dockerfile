FROM python:3.11-slim

WORKDIR /app

# 1. Salin dan install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Salin folder web-app
COPY web-app ./web-app

# 3. Port default Koyeb
ENV PORT=8000

# 4. Jalankan Uvicorn menyasar web-app.main:app
CMD ["sh", "-c", "uvicorn web-app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
