FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /opt/loadora
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt \
    && useradd --system --create-home loadora
COPY index.html ./
COPY src/ ./src/
COPY backend/app/ ./backend/app/
COPY backend/main.py backend/import_feeds.py backend/create_admin.py ./backend/
WORKDIR /opt/loadora/backend
USER loadora
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
