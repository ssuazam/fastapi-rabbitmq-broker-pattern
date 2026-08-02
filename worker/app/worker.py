import asyncio
import json
import os

import aio_pika
import motor.motor_asyncio

RABBIT_URL = os.environ.get("RABBIT_URL", "amqp://guest:guest@rabbitmq:5672/")
QUEUE_NAME = os.environ.get("QUEUE_NAME", "items_queue")
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://mongo:27017")
MONGO_DB = os.environ.get("MONGO_DB", "broker_lab")
MONGO_COLLECTION = os.environ.get("MONGO_COLLECTION", "items")

mongo_client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URL)
collection = mongo_client[MONGO_DB][MONGO_COLLECTION]


async def process_message(message: aio_pika.IncomingMessage):
    async with message.process():
        data = json.loads(message.body)
        result = await collection.insert_one(data)
        print(f"[worker] Stored item {result.inserted_id}: {data}", flush=True)


async def connect_with_retry():
    for attempt in range(1, 11):
        try:
            return await aio_pika.connect_robust(RABBIT_URL)
        except Exception as exc:
            print(f"[worker] RabbitMQ not ready, attempt {attempt}/10: {exc}", flush=True)
            await asyncio.sleep(3)
    raise RuntimeError("Could not connect to RabbitMQ after 10 attempts")


async def main():
    print("[worker] Starting broker consumer", flush=True)
    connection = await connect_with_retry()
    channel = await connection.channel()
    queue = await channel.declare_queue(QUEUE_NAME, durable=True)
    await queue.consume(process_message)
    print(f"[worker] Waiting for messages on {QUEUE_NAME}", flush=True)
    return connection


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    connection = loop.run_until_complete(main())
    try:
        loop.run_forever()
    finally:
        loop.run_until_complete(connection.close())
