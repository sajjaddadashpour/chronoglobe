FROM python:3.12-slim
WORKDIR /app
COPY server.py ./
COPY public ./public
RUN mkdir -p /app/queue
ENV PYTHONUNBUFFERED=1
CMD ["python3","server.py"]
