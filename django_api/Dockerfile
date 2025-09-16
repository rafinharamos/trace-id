FROM python:3.12-slim
WORKDIR /app
COPY ../huble_core.py /app/huble_core.py
COPY django_api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY django_api /app
EXPOSE 8000
CMD ["python","manage.py","runserver","0.0.0.0:8000"]
