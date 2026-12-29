# CELAH 5: base image yang sudah habis masa dukungannya
FROM python:3.9-slim-bullseye@sha256:b9e06687fbfc57f6fe563e94e4c8751e39513dde89afc120dc6f56afe5ffc761
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py config.py ./
EXPOSE 5000
# CELAH 6: tanpa USER, jadi container berjalan sebagai root
CMD ["python", "-m", "flask", "run", "--host=0.0.0.0"]
