# 390_Project

Starter files for the Kafka-on-GKE recovery experiment.

## Layout

- `producer/`: continuous Python producer
- `consumer/`: continuous Python consumer
- `k8s/`: Kubernetes manifests for the topic and workloads

## What The Apps Do

The producer writes JSON messages to Kafka continuously to `baseline-topic`. Each message includes:

- `producer_id`
- `message_id`
- `sent_at`

The consumer reads continuously and logs:

- observed timestamp
- partition
- offset
- message payload

## Build Images

This repo is configured for project id `infra-affinity-493918-d7`.

```bash
gcloud auth configure-docker us-central1-docker.pkg.dev
gcloud artifacts repositories create kafka-images \
  --repository-format=docker \
  --location=us-central1

docker build -t us-central1-docker.pkg.dev/infra-affinity-493918-d7/kafka-images/kafka-producer:latest ./producer
docker push us-central1-docker.pkg.dev/infra-affinity-493918-d7/kafka-images/kafka-producer:latest

docker build -t us-central1-docker.pkg.dev/infra-affinity-493918-d7/kafka-images/kafka-consumer:latest ./consumer
docker push us-central1-docker.pkg.dev/infra-affinity-493918-d7/kafka-images/kafka-consumer:latest
```

## Deploy

Apply the manifests:

```bash
kubectl apply -f k8s/topic.yaml
kubectl apply -f k8s/producer-deployment.yaml
kubectl apply -f k8s/consumer-deployment.yaml
```

## Inspect Logs

```bash
kubectl logs deployment/kafka-producer -n kafka -f
kubectl logs deployment/kafka-consumer -n kafka -f
```

## Grafana Dashboard

Apply the starter Kafka dashboard after `kube-prometheus-stack` is installed:

```bash
kubectl apply -f k8s/grafana-dashboard-kafka-baseline.yaml
kubectl rollout restart deployment/monitoring-grafana -n monitoring
```

Open Grafana and look for the `Kafka Recovery Baseline` dashboard.

Q1hrkXiJ3X6TRdFG0va5CWbVMmCPC2nH4sR6r9Iy