# FastAPI RabbitMQ Broker Pattern

Asynchronous message-processing demo built with FastAPI, RabbitMQ, a Python
worker, and MongoDB. The API accepts item creation requests and publishes them
as durable RabbitMQ messages. A separate worker consumes the queue and stores
the payloads in MongoDB.

This project was extracted and polished from a software architecture lab into a
standalone portfolio repository.

## Architecture

```text
Client
  |
  v
FastAPI producer  ->  RabbitMQ queue  ->  Python async worker  ->  MongoDB
```

## Features

- FastAPI producer with validation through Pydantic.
- Durable RabbitMQ queue and persistent messages.
- Async worker based on `aio-pika`.
- MongoDB persistence through Motor.
- Docker Compose environment with RabbitMQ Management UI.
- Clear service names and environment-based configuration.

## Tech Stack

- Python 3.11
- FastAPI
- RabbitMQ
- aio-pika
- MongoDB
- Motor
- Docker Compose

## Run Locally

```bash
docker compose up --build
```

The API runs at `http://localhost:8000`.

RabbitMQ Management runs at `http://localhost:15672`.

Default RabbitMQ credentials for the local container:

```text
guest / guest
```

## Try It

Health check:

```bash
curl http://localhost:8000/health
```

Publish an item:

```bash
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Architecture Patterns\",\"description\":\"Queued through RabbitMQ\"}"
```

Expected response:

```json
{
  "status": "queued",
  "queue": "items_queue"
}
```

The worker logs should show the stored item after consuming the message.

## Configuration

The services use environment variables so the project can move beyond Docker
Compose without code changes.

| Variable | Default |
|---|---|
| `RABBIT_URL` | `amqp://guest:guest@rabbitmq:5672/` |
| `QUEUE_NAME` | `items_queue` |
| `MONGO_URL` | `mongodb://mongo:27017` |
| `MONGO_DB` | `broker_lab` |
| `MONGO_COLLECTION` | `items` |

## Portfolio Notes

This repository demonstrates the broker pattern: producers do not call workers
directly, and RabbitMQ absorbs work between services. It is useful as a compact
example of asynchronous architecture, service boundaries, durable messaging,
and containerized local infrastructure.

## Author

Santiago Suaza
