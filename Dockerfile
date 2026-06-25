FROM python:3.11-slim

# Variables de entorno óptimas para producción
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=5000

WORKDIR /app

# Instalar dependencias primero (aprovecha caché de capas)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código y el modelo
COPY . .

EXPOSE $PORT

# Gunicorn: 2 workers síncronos, timeout amplio para inferencia con scikit-learn
CMD gunicorn --bind 0.0.0.0:$PORT \
    --workers 2 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile - \
    app:app