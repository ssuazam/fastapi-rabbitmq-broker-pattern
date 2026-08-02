import json
import os
from datetime import datetime, timezone

import aio_pika
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

RABBIT_URL = os.environ.get("RABBIT_URL", "amqp://guest:guest@rabbitmq:5672/")
QUEUE_NAME = os.environ.get("QUEUE_NAME", "items_queue")

app = FastAPI(
    title="Broker Pattern API",
    description="Publishes item events to RabbitMQ for asynchronous processing.",
    version="1.0.0",
)


class Item(BaseModel):
    name: str = Field(..., min_length=1, example="Architecture Patterns")
    description: str = Field(..., min_length=1, example="Message published through RabbitMQ")


async def get_connection():
    return await aio_pika.connect_robust(RABBIT_URL)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "broker-pattern-api"}


@app.post("/items", status_code=202)
async def publish_item(item: Item):
    payload = {
        **item.dict(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        connection = await get_connection()
        async with connection:
            channel = await connection.channel()
            await channel.declare_queue(QUEUE_NAME, durable=True)
            message = aio_pika.Message(
                body=json.dumps(payload).encode(),
                content_type="application/json",
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
            )
            await channel.default_exchange.publish(message, routing_key=QUEUE_NAME)
        return {"status": "queued", "queue": QUEUE_NAME, "item": payload}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Broker unavailable: {exc}") from exc
