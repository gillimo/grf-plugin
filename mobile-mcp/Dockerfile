FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY verifier.py server.py transport.py ./
RUN useradd --create-home --uid 10001 grf
USER 10001
EXPOSE 8080
CMD ["python","-m","uvicorn","server:app","--host","0.0.0.0","--port","8080","--workers","1","--no-access-log","--no-proxy-headers","--timeout-keep-alive","5","--limit-concurrency","32"]
