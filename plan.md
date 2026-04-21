# Visualizing Recovery Behavior in Apache Kafka on Kubernetes (GKE)

## 1. Overview

This project investigates how a distributed system recovers from failure by deploying an Apache Kafka cluster on Kubernetes and analyzing its behavior under controlled fault conditions.

The primary goal is to observe, measure, and visualize system recovery, focusing on metrics such as consumer lag, throughput, and recovery time. The emphasis is on producing clear, interpretable visualizations that explain how Kafka responds to disruptions.

---

## 2. Objectives

### Core Objectives
- Deploy a functional Kafka cluster on Kubernetes (GKE)
- Generate sustained producer/consumer workloads
- Instrument the system with monitoring tools
- Inject controlled failures into the system
- Measure and visualize recovery behavior

### Evaluation Goals
- Quantify how quickly Kafka recovers from failure
- Analyze how failures affect lag and throughput
- Identify which metrics best indicate system health

---

## 3. System Architecture

### Components
- Kafka Cluster
  - 3 brokers
  - KRaft mode (preferred) or Zookeeper-based
- Producer
  - Generates continuous message stream
- Consumer
  - Reads messages and tracks lag
- Kubernetes Cluster
  - Hosted on GKE
- Observability Stack
  - Prometheus (metrics collection)
  - Grafana (visualization)

### Data Flow
Producer → Kafka brokers → Consumer → Prometheus → Grafana

---

## 4. Tools and Technologies

- Kubernetes (GKE)
- Docker
- Apache Kafka (Helm or Strimzi)
- Prometheus
- Grafana
- (Optional) OpenTelemetry / Jaeger

---

## 5. Implementation Plan

### Phase 1: Cluster Setup

**Goal:** Deploy a working Kafka cluster with producer and consumer.

**Steps:**
1. Create GKE cluster
2. Install Kafka using Helm or Strimzi
3. Create Kafka topic with multiple partitions
4. Implement producer script (continuous message generation)
5. Implement consumer script (reads messages and logs offsets)

**Deliverables:**
- Kafka cluster running with 3 brokers
- Producer and consumer functioning

**Completion Criteria:**
- Continuous message flow
- Increasing topic offsets
- Consumer keeps up under baseline load

---

### Phase 2: Observability Setup

**Goal:** Collect and visualize system metrics.

**Steps:**
1. Deploy Prometheus
2. Configure scraping of Kafka metrics
3. Deploy Grafana
4. Build dashboards

**Required Metrics:**
- Consumer lag
- Throughput (messages/sec)
- Broker CPU/memory
- Request latency

**Deliverables:**
- Working Grafana dashboard

**Completion Criteria:**
- Live metrics visible
- Stable baseline metrics

---

### Phase 3: Baseline Measurement

**Goal:** Establish normal system behavior.

**Steps:**
1. Run system without failures
2. Record lag, throughput, latency
3. Save graphs/screenshots

**Completion Criteria:**
- Stable lag (near zero)
- Consistent throughput

---

### Phase 4: Failure Injection

#### Scenario 1: Broker Failure

**Steps:**
- Kill one Kafka broker pod

**Metrics:**
- Lag spike
- Throughput drop
- Recovery time

**Completion Criteria:**
- Detectable lag spike
- System recovers after leader election

---

#### Scenario 2: Resource Throttling

**Steps:**
- Limit CPU/memory for one broker

**Metrics:**
- Latency increase
- Lag growth

**Completion Criteria:**
- Measurable degradation observed

---

#### Scenario 3: Producer Overload

**Steps:**
- Increase producer rate significantly

**Metrics:**
- Lag growth rate
- Throughput plateau

**Completion Criteria:**
- System saturation observed

---

#### (Optional) Scenario 4: Network Delay

**Steps:**
- Inject latency between services

**Completion Criteria:**
- Increased lag due to delay

---

### Phase 5: Analysis and Visualization

**Goal:** Produce interpretable results.

**Steps:**
1. Compare baseline vs failure vs recovery
2. Generate graphs
3. Annotate failure/recovery points

**Deliverables:**
- 3–5 key graphs
- Written explanations

**Completion Criteria:**
- Clear visualization of failure and recovery

---

## 6. Evaluation Metrics

### Primary Metrics
- Consumer lag
- Throughput
- Recovery time
- Latency

### Derived Insights
- Time to detect failure
- Time to stabilize
- Severity of degradation

---

## 7. Scope Constraints

- Limit to 3 core failure scenarios
- Focus on Kafka only
- Prioritize visualization clarity over feature complexity

---

## 8. Final Deliverables

- Kafka deployment on Kubernetes
- Producer/consumer scripts
- Grafana dashboards
- Experiment results
- Final report with analysis

---

## 9. Progress Tracking Checklist

### Setup
- [ ] GKE cluster created
- [ ] Kafka deployed
- [ ] Topic created
- [ ] Producer working
- [ ] Consumer working

### Observability
- [ ] Prometheus deployed
- [ ] Grafana deployed
- [ ] Dashboard created
- [ ] Metrics verified

### Experiments
- [ ] Baseline recorded
- [ ] Broker failure tested
- [ ] Resource throttling tested
- [ ] Overload tested

### Analysis
- [ ] Graphs generated
- [ ] Recovery times measured
- [ ] Comparisons made
- [ ] Final writeup completed

