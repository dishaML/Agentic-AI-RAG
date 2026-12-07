FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ANONYMIZED_TELEMETRY=False
RUN apt-get update && apt-get install -y --no-install-recommends build-essential tesseract-ocr-eng && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /opt/tessdata && cp /usr/share/tesseract-ocr/*/tessdata/eng.traineddata /opt/tessdata/
ENV TESSDATA_PREFIX=/opt/tessdata
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home appuser && mkdir -p /app/data && chown -R appuser:appuser /app
USER appuser
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.getenv('PORT','8501')+'/_stcore/health')"
CMD ["sh","-c","exec streamlit run app.py --server.address=0.0.0.0 --server.port=${PORT:-8501} --server.headless=true"]
