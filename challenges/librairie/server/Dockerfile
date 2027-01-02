FROM python:3.12-slim
WORKDIR /srv
RUN pip install --no-cache-dir Flask==3.1.3 waitress==3.0.2
COPY app.py .
USER nobody
CMD ["waitress-serve", "--listen=0.0.0.0:8001", "app:app"]
