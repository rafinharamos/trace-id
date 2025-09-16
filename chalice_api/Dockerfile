FROM python:3.12-slim
WORKDIR /app
COPY ../huble_core.py /app/huble_core.py
COPY ../huble_chalice.py /app/huble_chalice.py
COPY chalice_api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY chalice_api /app
EXPOSE 8000
CMD ["chalice","local","--host","0.0.0.0","--port","8000","--stage","dev"]
