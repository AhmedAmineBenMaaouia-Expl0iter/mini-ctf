FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
COPY tools tools
COPY challenges challenges
ENV FLASK_APP=app
RUN useradd --create-home ctf && mkdir instance && chown ctf instance
USER ctf
CMD ["waitress-serve", "--listen=0.0.0.0:5000", "--call", "app:create_app"]
