FROM python:3.12-slim
WORKDIR /app
COPY server.py rulers_db.py card_guard.py atlas_db.py labels.py cite.py point.py places3d.py ./
COPY data ./data
COPY public ./public
RUN mkdir -p /app/queue
ENV PYTHONUNBUFFERED=1
CMD ["python3","server.py"]
