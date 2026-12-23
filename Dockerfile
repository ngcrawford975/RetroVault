FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask==3.1.1 gunicorn==23.0.0
COPY app.py /app/app.py
COPY templates /app/templates
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["gunicorn","-b","0.0.0.0:8080","--workers","2","--threads","4","app:app"]
