FROM python:3.13-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f AS rakit
WORKDIR /rakit
COPY requirements.txt .
RUN pip install --no-cache-dir --target=/deps -r requirements.txt

# Distroless: tanpa shell, tanpa pip, dan berjalan sebagai pengguna non-root.
FROM gcr.io/distroless/python3-debian13:nonroot@sha256:ea9e345788506e3b546f48ac256f461ab4c98bd08360878ae27fb1ec500304f0
WORKDIR /app
COPY --from=rakit /deps /deps
COPY app.py config.py ./
ENV PYTHONPATH=/deps PYTHONDONTWRITEBYTECODE=1
USER nonroot
EXPOSE 5000
ENTRYPOINT ["python3", "-m", "flask", "run", "--host=0.0.0.0"]
