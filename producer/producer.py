import json
import os
import signal
import sys
import time
from datetime import datetime, timezone

from kafka import KafkaProducer


BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "my-cluster-kafka-bootstrap.kafka.svc.cluster.local:9092",
)
TOPIC = os.getenv("KAFKA_TOPIC", "test-topic")
PRODUCER_ID = os.getenv("PRODUCER_ID", "producer-1")
MESSAGES_PER_SECOND = float(os.getenv("MESSAGES_PER_SECOND", "5"))
ACKS = os.getenv("KAFKA_ACKS", "all")

running = True


def handle_shutdown(signum, frame):
    del signum, frame
    global running
    running = False


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def main():
    if MESSAGES_PER_SECOND <= 0:
        raise ValueError("MESSAGES_PER_SECOND must be greater than 0")

    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    producer = KafkaProducer(
        bootstrap_servers=BOOTSTRAP_SERVERS.split(","),
        acks=ACKS,
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
    )

    interval_seconds = 1.0 / MESSAGES_PER_SECOND
    message_count = 0

    print(
        f"starting producer topic={TOPIC} bootstrap={BOOTSTRAP_SERVERS} "
        f"rate={MESSAGES_PER_SECOND}/s producer_id={PRODUCER_ID}",
        flush=True,
    )

    try:
        while running:
            message_count += 1
            payload = {
                "producer_id": PRODUCER_ID,
                "message_id": message_count,
                "sent_at": utc_now(),
            }

            future = producer.send(TOPIC, value=payload)
            metadata = future.get(timeout=10)
            print(
                json.dumps(
                    {
                        "event": "message_sent",
                        "topic": metadata.topic,
                        "partition": metadata.partition,
                        "offset": metadata.offset,
                        "payload": payload,
                    }
                ),
                flush=True,
            )
            time.sleep(interval_seconds)
    except Exception as exc:
        print(f"producer error: {exc}", file=sys.stderr, flush=True)
        raise
    finally:
        producer.flush()
        producer.close()
        print("producer stopped", flush=True)


if __name__ == "__main__":
    main()
