FROM python:3.12-slim
WORKDIR /app
COPY server.py rulers_db.py card_guard.py atlas_db.py labels.py cite.py point.py towns.py places3d.py reports.py ./
COPY data ./data
COPY public ./public
COPY tools/check/anchors.json ./tools/check/anchors.json
RUN mkdir -p /app/queue
ENV PYTHONUNBUFFERED=1
CMD ["python3","server.py"]
