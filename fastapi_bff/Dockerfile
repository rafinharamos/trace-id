FROM python:3.12-slim
WORKDIR /app
COPY ../huble_core.py /app/huble_core.py
COPY fastapi_bff/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY fastapi_bff/main.py /app/main.py
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host","0.0.0.0","--port","8000"]
