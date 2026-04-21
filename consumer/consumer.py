import json
import os
import signal
import sys
from datetime import datetime, timezone

from kafka import KafkaConsumer


BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "my-cluster-kafka-bootstrap.kafka.svc.cluster.local:9092",
)
TOPIC = os.getenv("KAFKA_TOPIC", "test-topic")
GROUP_ID = os.getenv("KAFKA_GROUP_ID", "baseline-consumer-group")
AUTO_OFFSET_RESET = os.getenv("AUTO_OFFSET_RESET", "earliest")

running = True


def handle_shutdown(signum, frame):
    del signum, frame
    global running
    running = False


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def deserialize_message(value):
    text = value.decode("utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "raw_message": text,
            "format": "plain_text",
        }


def main():
    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=BOOTSTRAP_SERVERS.split(","),
        group_id=GROUP_ID,
        auto_offset_reset=AUTO_OFFSET_RESET,
        enable_auto_commit=True,
        value_deserializer=deserialize_message,
    )

    print(
        f"starting consumer topic={TOPIC} bootstrap={BOOTSTRAP_SERVERS} "
        f"group_id={GROUP_ID}",
        flush=True,
    )

    try:
        while running:
            records = consumer.poll(timeout_ms=1000)
            for topic_partition, messages in records.items():
                for message in messages:
                    print(
                        json.dumps(
                            {
                                "event": "message_received",
                                "observed_at": utc_now(),
                                "topic": topic_partition.topic,
                                "partition": topic_partition.partition,
                                "offset": message.offset,
                                "payload": message.value,
                            }
                        ),
                        flush=True,
                    )
    except Exception as exc:
        print(f"consumer error: {exc}", file=sys.stderr, flush=True)
        raise
    finally:
        consumer.close()
        print("consumer stopped", flush=True)


if __name__ == "__main__":
    main()
