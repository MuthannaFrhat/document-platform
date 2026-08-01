import json

from confluent_kafka import Consumer

from app.worker import run_job

import os

kafka_servers = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

consumer = Consumer({
    "bootstrap.servers": kafka_servers,
    "group.id": "document-workers",
    "auto.offset.reset": "earliest"
})


def consume_jobs():
    consumer.subscribe(["document-jobs"])

    print("Worker is waiting for jobs...")

    try:
        while True:
            message = consumer.poll(1.0)

            if message is None:
                continue

            if message.error():
                print(f"Consumer error: {message.error()}")
                continue

            message_text = message.value().decode("utf-8")
            job_message = json.loads(message_text)

            job_id = job_message["job_id"]

            print(f"Processing job: {job_id}")
            run_job(job_id)

    finally:
        consumer.close()


if __name__ == "__main__":
    consume_jobs()