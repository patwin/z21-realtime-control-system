FROM public.ecr.aws/docker/library/python:3.11-slim-bookworm

RUN apt-get update && apt-get install -y \
    gcc \
    libc6-dev \
    librdkafka-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /persistence-service

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "main"]