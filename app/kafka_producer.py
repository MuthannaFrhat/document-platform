import json
from confluent_kafka import Producer


import os

kafka_servers = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "localhost:9092"
)

producer = Producer({
    "bootstrap.servers": kafka_servers
})





def delivery_report(error, message):
    if error:
        print(f"Message failed: {error}")
    else:
        print(
            f"Job message delivered to {message.topic()} "
            f"partition {message.partition()}"
        )





def publish_job(job_id: str):
    """
    Publishes a job message to the Kafka topic.

    Args:
        job_id (str): The ID of the job to be published.
    """
    job_message = {
        "job_id": job_id
    }
    job_message = json.dumps(job_message)
    producer.produce(
        topic="document-jobs",
        value=job_message,
        callback=delivery_report
    )
    producer.flush()
