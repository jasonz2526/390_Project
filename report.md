# Visualizing Recovery Behavior in Apache Kafka on Kubernetes (GKE)

**Project Team Name:** `Distributed Chaos`  
**Members:** Jason Zhao

## Goals

The goal of this project was to study how a distributed messaging system behaves under failure and recovery. I chose Apache Kafka because it is a common distributed event streaming platform, and I deployed it on Google Kubernetes Engine (GKE) to observe both application level recovery and Kubernetes managed infrastructure recovery. Our specific objectives were to create a working Kafka cluster, generate sustained producer and consumer traffic, instrument the system with Prometheus and Grafana, and then inject controlled disruptions to see how the system responded. The main metrics of interest were broker availability, consumer lag, throughput-related activity, CPU, JVM memory, and recovery time.

## What I Did

I built a 3 node Kafka deployment on GKE using Strimzi. In this configuration, each Kafka pod served as both a broker and a controller. I created a topic called `baseline-topic` with three partitions so that message data was distributed and replicated across the cluster. This setup gave us a realistic small scale distributed system that could continue functioning when one pod failed.

To create a continuous workload, I wrote a Python producer and consumer. The producer code in [producer/producer.py](/Users/jasonzhao/CS390/project/producer/producer.py:1) sends JSON messages continuously to Kafka at a configurable rate using `kafka-python`. Each message includes a producer ID, a sequential message ID, and a send timestamp. The consumer in [consumer/consumer.py](/Users/jasonzhao/CS390/project/consumer/consumer.py:1) continuously polls Kafka, logs message metadata such as topic, partition, and offset, and prints the consumed payload. 

I containerized both applications with Docker using separate Dockerfiles and requirement files under [producer/](/Users/jasonzhao/CS390/project/producer/Dockerfile:1) and [consumer/](/Users/jasonzhao/CS390/project/consumer/Dockerfile:1). The images were pushed to Google Artifact Registry and deployed to Kubernetes with manifests in [k8s/producer-deployment.yaml](/Users/jasonzhao/CS390/project/k8s/producer-deployment.yaml:1), [k8s/consumer-deployment.yaml](/Users/jasonzhao/CS390/project/k8s/consumer-deployment.yaml:1), and [k8s/topic.yaml](/Users/jasonzhao/CS390/project/k8s/topic.yaml:1).

For observability, I installed Prometheus and Grafana through `kube-prometheus-stack`, enabled Kafka metrics in Strimzi, and built a Grafana dashboard stored in [k8s/grafana-dashboard-kafka-baseline.yaml](/Users/jasonzhao/CS390/project/k8s/grafana-dashboard-kafka-baseline.yaml:1). The dashboard tracked Kafka broker scrape health, process CPU, JVM memory, group coordinator event processing time, replica fetcher request rate, throughput bytes in/out, pod readiness, pod restarts, and various other metrics. A large part of the work involved adapting the dashboard to the actual metrics exposed by Strimzi, since several expected metric names differed from textbook examples and had to be discovered directly in Prometheus.

The setup process took substantial debugging. I first tried a Bitnami Kafka Helm chart, but image pull failures forced us to switch to Strimzi. I also hit GCP quota limitations when creating the cluster, installed `gke-gcloud-auth-plugin` to restore `kubectl` access, rebuilt Docker images for `linux/amd64` after hitting an architecture mismatch on Apple silicon, and adjusted the Strimzi manifest to use `KafkaNodePool` resources because newer Strimzi versions no longer accepted the older single-resource pattern by itself. In practice, a large part of the project was not only writing code, but also learning how the surrounding cloud, Kubernetes, and Kafka tooling behaved under real conditions.

## Questions

This project was guided by the following experimental questions:

1. How does a 3 broker Kafka cluster on Kubernetes respond when one Kafka pod is deleted?
2. Which observable metrics best show failure, recovery, and stabilization?
3. Does the producer/consumer workload continue successfully during a single broker failure?
4. How sensitive are the chosen dashboard metrics to workload changes such as increased producer rate?
5. Which parts of recovery are handled mainly by Kubernetes, and which are handled mainly by Kafka?

## Experiments and Results Summary

I first established a baseline. The producer sent messages continuously to `baseline-topic` at approximately five messages per second, while the consumer continuously read and logged them. During this phase, Kafka pod health remained stable, offsets increased continuously, and the dashboard showed steady CPU, JVM memory, and replication related activity. This gave us a normal operating reference for later comparisons.

Our main failure experiment was broker failure injection. I manually deleted one Kafka pod with `kubectl delete pod my-cluster-dual-role-0 -n kafka`. Kubernetes recreated the pod automatically, and Kafka reintegrated it into the cluster. During this event, several metrics changed visibly. Kafka process CPU spiked because the remaining brokers had to handle additional metadata and recovery work. Group coordinator event processing max also spiked, which is consistent with increased coordination overhead such as consumer heartbeats, reconnects, and possible rebalance related events. Replica fetcher request rate dropped not only for the removed broker, but also for the other brokers, showing that replication activity is cluster wide and depends on all brokers communicating with each other. After the replacement pod returned and the system stabilized, these metrics moved back toward baseline. A screenshot of the dashboard in the aftermath of a pod deletion can be found in the repo, with the pod that was deleted being highlighted across the multiple graphs.

I also briefly explored a producer-overload scenario by increasing the producer message rate to 50, 500, and 5000 message per second. The resulting changes were smaller than the broker failure scenario. This suggested that the cluster had enough capacity to absorb the increased workload, and it also showed that some metrics, such as group coordinator event processing max, are much more sensitive to coordination disruptions than to modest throughput increases.

Overall, the most useful metrics for explaining recovery were broker scrape health, pod readiness, Kafka process CPU, replica fetcher request rate, and throughput bytes in/out. Consumer lag was identified as one of the most valuable missing client facing signals, and I began integrating a Kafka exporter to expose lag oriented metrics, although that part of the observability pipeline was not fully completed by the end of the work.


## Conclusion / Debrief

This project successfully demonstrated that Kafka on Kubernetes can recover from a single broker pod failure while continuing to support a live producer/consumer workload. Kubernetes handled pod replacement at the infrastructure level, while Kafka handled application level recovery such as reestablishing replication and continuing broker operations. The dashboard made that recovery visible in a way that raw pod status alone could not.

The biggest obstacles were practical systems issues rather than algorithmic ones. I encountered GCP quota limits, Helm image issues, Kubernetes authentication plugin problems, cross architecture Docker image builds, shifting Strimzi APIs, and metric name mismatches between expected examples and actual exposed data. These obstacles were important because they reflected the real complexity of distributed systems work: getting the experiment running reliably required debugging across the cloud platform, container tooling, Kubernetes, Kafka, and monitoring stack.

The most interesting takeaway was that recovery is visible at multiple layers. A pod deletion is easy to observe at the Kubernetes level, but the more meaningful behavior appears in Kafka metrics such as replication activity, coordination latency, and CPU spikes. In other words, the experiment showed not only that the system recovered, but also how that recovery consumed resources and briefly changed cluster behavior. Future improvements would include completing consumer lag export, adding under-replicated partition metrics, automating repeated failure scenarios, and testing heavier overload and resource throttling experiments.
