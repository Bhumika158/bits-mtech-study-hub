# Session 15 — Deployment Architecture, Model Serving and MLOps

SS ZG662 | Dr. Minati Rath | 14 November 2026 | 1h 49m 59s

[Master index](README.md) · [Session 13 — Runtime Evaluation](SESSION-13-Runtime-Evaluation-and-Monitoring.md) · [MLOps Practical Master Reference](MLOPS-PRACTICALS.md)

## Reading guide and source boundaries

Primary sources: November 14 transcript (41 pages) and consolidated Intro_AI_Watermarked.pdf physical pages 558–597. The instructor explicitly teaches Session 15 before Session 14 (model selection/trade-offs, PDF pp.526–557), which she defers. Session 16 concerns the AI/software development lifecycle. Do not renumber the lectures by recording order.

[Taught] = classroom discussion; [PPT] = official slide material; [Supplement] = reconstructed code, examples, diagrams or technical clarification. The twelve previously provided DATA303 practical sheets match many of the demonstrations and are already explained in the linked practical master. This chapter integrates their architectural purpose rather than duplicating every lab. Exact screen-shared code and the separate Kubernetes demo files are not available; examples below are independently constructed, not claimed to reproduce classroom execution. All diagrams are supplementary visual explanations.

**Exam guidance (transcript pp.39–40, 1:48:38–1:49:26):** the emphasis is managerial decisions, system design, module selection, batch versus streaming and data flow, not writing deployment programs. Earlier announcement: Quiz 2 primarily sessions 9–13 (10 marks), Quiz 3 sessions 14–16 (10 marks); Quiz 2 intended to open November 14 for one week and Quiz 3 after Session 16 for 48 hours. These are historical announcements, not verified current deadlines.

## 0. Start here — the gap between training and delivering a working AI system

Suppose a data scientist creates a churn classifier on a laptop. It predicts whether a customer may stop using a telecom service. The accuracy is good on a held-out test set. The scientist emails a Python file to the engineering team. What happens next?

The engineer's Python version differs. A library is missing. The model expects monthly charges in one feature position but the UI sends it in another. A thousand users arrive simultaneously. A server restarts. The model gives plausible answers, but the business cannot trace which version produced them. None of these problems are solved by improving test accuracy alone.

Deployment is the process of making trained intelligence available to real applications, reliably, securely and repeatedly. Training builds a learned artifact; serving executes it on new input; deployment installs and exposes the service; orchestration manages running instances; MLOps manages the lifecycle from data and training to monitoring and controlled replacement.

```mermaid
flowchart TD
 A["Historical data"] --> B["Train and validate model"]
 B --> C["Versioned model artifact"]
 C --> D["Package artifact, code and dependencies"]
 D --> E["Build container image"]
 E --> F["Deploy running instances"]
 F --> G["Serving API"]
 G --> H["Application / business workflow"]
 H --> I["Observed outcomes and monitoring"]
 I --> J["Governed improvement and new version"]
 J --> B
```

The lecture builds on Session 12 (offline release evidence) and Session 13 (runtime evidence). This session answers how the components are connected and operated.

## 1. Evolution of deployment [Taught; PPT 563–565]

### 1.1 Traditional deployment

One physical server runs one operating system and applications directly install libraries. Example: App A needs Python 3.10 and one library release; App B needs an incompatible runtime. Installing or upgrading globally may break A. A team can isolate with virtual environments or separate hosts, but operating-system packages and infrastructure differences remain. Traditional deployment is not inherently wrong; it can be simplest for a small stable system.

### 1.2 Virtual machines and hypervisors

A physical machine contains CPU, memory, disk and network devices. A hypervisor virtualizes hardware resources, allowing distinct VMs to run guest operating systems. The professor gives Windows host running Linux as example. A hosted (type 2) hypervisor runs on a host OS; a type 1 hypervisor runs directly on hardware.

```mermaid
flowchart TD
 H["Physical hardware"] --> HV["Hypervisor (type 1 example)"]
 HV --> V1["VM 1: guest Linux"]
 HV --> V2["VM 2: guest Windows"]
 V1 --> A1["Libraries and app A"]
 V2 --> A2["Libraries and app B"]
```

A hypervisor is not itself a VM. Each VM normally has its own guest kernel, memory allocation and virtual devices. This supports strong isolation and different OS kernels but entails overhead.

### 1.3 Containers

Instead of giving each application a whole guest operating system, isolate application processes and package user-space code, libraries and configuration. Containers normally share the host kernel. On Windows/macOS, Linux containers typically run through a Linux VM or equivalent backend; compatibility still depends on OS kernel and CPU architecture. A container engine is not a hypervisor.

```mermaid
flowchart TD
 H["Hardware"] --> OS["Host OS / compatible kernel"]
 OS --> E["Container engine and runtime"]
 E --> C1["Container A: app + Python 3.10 + libraries"]
 E --> C2["Container B: app + separate dependencies"]
 E --> C3["Container C: database service"]
```

| Property | Traditional | VM | Container |
|---|---|---|---|
| Isolation | Processes / OS facilities | Virtual hardware + guest OS | Process and resource isolation |
| Kernel | Shared | Separate guest kernel | Usually shared host kernel |
| Packaging | Install directly | Guest OS image and app | Image with app/user-space dependencies |
| Typical overhead | Low | Higher | Lower than full VM in many cases |
| Portability | Depends on environment | VM-compatible infrastructure | Compatible container runtime/kernel/architecture |
| Suitable when | Simple controlled app | Different OS or stronger isolation requirements | Repeatable service packaging |

### 1.4 Why Kubernetes follows containers

Containerization answers "How do I run one packaged service?" Orchestration answers "How do I maintain many service instances across machines, route traffic, replace failures and update versions?" Kubernetes manages workloads described as desired state. It does not combine several Docker images into a new Docker image, nor automatically know which model should call which other model. Developers define service interfaces, dependency flows and routing.

Professor's organizational example: many banking models for segments, regions and cascades may coexist. The quoted count of 50 from an informal conversation is an anecdote, not a verified inventory or prescription. A single model per country is not a universal requirement; evaluate population, semantics, regulatory constraints and operational cost.

## 2. Docker fundamentals [Taught; PPT 566–577]

### 2.1 Singer analogy: why environment consistency matters

The professor describes a singer attending concerts where a microphone or speaker fails. The singer carries compatible equipment to reduce variation, but it still must connect to the venue. Similarly, build an application with its required runtime and libraries instead of manually recreating them in development, testing, certification and production. Containers do not package every external dependency: network, secrets, GPU drivers, databases, volume data and host kernel still need contracts.

### 2.2 Dockerfile vs image vs container

| Term | Meaning | Analogy |
|---|---|---|
| Dockerfile | Text recipe with build instructions | Recipe |
| Image | Built read-only layered package with runtime metadata | Prepared packaged meal |
| Container | Instance created from image with runtime configuration and writable layer | Meal being served |
| Registry | Stores and distributes images | Warehouse |
| Tag | Convenient name pointing to an image version | Label |
| Digest | Content-based immutable identifier | Exact fingerprint |

```mermaid
flowchart LR
 F["Dockerfile + build context"] -->|"docker build"| I["Image"]
 I -->|"docker push"| R["Image registry"]
 R -->|"docker pull"| I2["Same approved image"]
 I2 -->|"docker run"| C1["Container 1"]
 I2 -->|"docker run"| C2["Container 2"]
```

One image can create multiple independently running containers. Changing one container's writable layer does not change the original image. Rebuild and version an image when dependencies or code change. Container persistence needs volumes or external storage; deleting/replacing container may remove its local writable state.

### 2.3 Docker client/server architecture

```mermaid
flowchart TD
 U["Developer / CI runner"] --> CLI["Docker CLI"]
 CLI -->|"Engine API / local socket"| D["Docker daemon"]
 D --> IM["Images"]
 D --> C["Containers"]
 D --> N["Networks"]
 D --> V["Volumes"]
 D <-->|"pull and push"| R["Registry, e.g. Docker Hub"]
```

Docker CLI sends requests to daemon, which manages images, containers, networks and volumes and interacts with registry. Docker Desktop provides an integrated local environment and GUI; Docker Hub is an image registry/community, not automatically a running application host. Local builds do not intrinsically require a Docker Hub account; authenticated/private pulls or publishing may require credentials. Licensing, quotas and hosting prices depend on provider/account; no assumption that every use is free.

### 2.4 Dependencies: Node.js, MySQL and multiple models

A student asks whether MySQL and Node.js are separate images or packages inside one container. Official images are available for many runtimes and services. Use a Python base image for ML API, Node image for JS frontend and a separate MySQL service/container (or managed database) where appropriate. They are not automatically bundled inside every Docker container.

```mermaid
flowchart LR
 UI["Node.js frontend container"] --> API["Python model API container"]
 API --> DB["MySQL service / managed DB"]
 API --> M["Model artifact inside image or versioned storage"]
```

If models need incompatible dependencies, separate serving images can isolate them. If models share compatible runtime and have similar scaling requirements, a single serving process may be simpler. Avoid unnecessary microservices: weigh latency, scaling independence, isolation, observability and team ownership.

### 2.5 Dockerfile instructions from the PPT

| Instruction | Purpose |
|---|---|
| FROM | Choose base image |
| WORKDIR | Set working directory |
| COPY / ADD | Bring files into build; ADD has extra behavior |
| RUN | Execute build-time command creating image changes |
| CMD | Default command/arguments at runtime |
| ENTRYPOINT | Main executable for container |
| EXPOSE | Document intended container port; does not publish it |
| ENV | Set environment variables |
| USER | Set runtime/build user for later instructions |
| VOLUME | Declare mount location |
| LABEL | Metadata |
| MAINTAINER | Legacy metadata instruction; prefer LABEL |

Original PPT p.577 demonstration (preserved):
```dockerfile
FROM ubuntu:latest
RUN mkdir /vim
RUN apt update
RUN apt install vim -y
WORKDIR /vim
ENTRYPOINT ["/bin/bash"]
```

This builds an Ubuntu-based image containing Vim; running with an interactive terminal starts bash in /vim. Supplement: for reproducibility pin base version/digest rather than latest; combine apt update and install in one RUN and remove cached package lists as appropriate. This is a teaching sample, not hardened production image.

```bash
docker build -t vim-demo .
docker run --rm -it vim-demo
```

-t tags the image; final dot is build context; --rm removes stopped container; -it gives interactive terminal. Docker build reads Dockerfile and context, not an already running container. ENTRYPOINT runs at container start; RUN executes during build.

### 2.6 Environment and requirements.txt

Professor describes installing dependencies, verifying versions, freezing the environment and choosing a notebook kernel. A Python virtual environment isolates Python packages on a machine; a Jupyter kernel chooses an interpreter for notebook execution. Neither is the same as a container.

```bash
python -m venv .venv
# Activate using platform-appropriate command
python -m pip install pandas streamlit matplotlib
python -m pip check
python -m pip freeze > requirements.txt
```

requirements.txt normally lists package specifications such as pandas==version, not lines of shell commands beginning pip install. Install using python -m pip install -r requirements.txt. Freeze from clean tested environment; transitive dependency versions, Python version and platform matter. Freeze alone does not guarantee reproducibility across hardware or operating systems. Keep secrets and unnecessary files out of image/build context.

Class setup: enable virtualization if required by Windows backend, install WSL where appropriate, install Docker Desktop, check docker version and docker info. Follow organization policy on managed devices; do not bypass disabled virtualization. On native Linux Docker Engine can run Linux containers without WSL. Exact current installer steps depend on OS/provider and are not part of this conceptual reference.

## 3. Practical A — Streamlit dashboard inside Docker [Taught pp.14–19; related lab P9/P6]

**Problem:** demonstrate that a small Python application can run inside a packaged environment and expose a browser interface without manually installing a separate web server.

Given a small CSV, show rows and a chart. This is data visualization, not necessarily ML inference. The lecture first demonstrates development and serving combined because it is simpler for beginners.

Project:
```text
dashboard/
  app.py
  dataset.csv
  requirements.txt
  Dockerfile
```

Supplementary CSV:
```csv
month,orders
Jan,120
Feb,150
Mar,130
```

app.py:
```python
import streamlit as st
import pandas as pd

df = pd.read_csv('dataset.csv')
st.title('Orders dashboard')
st.dataframe(df)
st.bar_chart(df.set_index('month')['orders'])
st.success('Dashboard running')
```

requirements.txt (minimal illustrative list; freeze compatible tested versions for real use):
```text
streamlit
pandas
```

Dockerfile:
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py dataset.csv ./
EXPOSE 8501
CMD ["streamlit","run","app.py","--server.address=0.0.0.0","--server.port=8501"]
```

Commands:
```bash
docker build -t docker-dashboard-app:demo .
docker run --rm -p 127.0.0.1:8501:8501 docker-dashboard-app:demo
```

Open http://localhost:8501 in browser. Expected: table with Jan/Feb/Mar and three bars of 120/150/130. No measured execution output available. COPY requirements first enables caching of dependency layer when app changes. --no-cache-dir avoids pip download cache. EXPOSE documents port. CMD launches Streamlit server. Host port 8501 maps to container port 8501; 127.0.0.1 restricts published port to local host. If host port occupied, change first port to 8502 and browse localhost:8502; container still listens on 8501.

```mermaid
flowchart LR
 B["Browser localhost:8501"] --> H["Host port 8501"]
 H --> C["Container port 8501"]
 C --> S["Streamlit server"]
 S --> P["app.py reads CSV"]
 P --> S
 S --> B
```

Streamlit is a Python UI framework with a built-in server, not inherently restricted to localhost. It can be hosted with appropriate network and security configuration. Docker is not hosting by itself; a machine must run container. For a public API that other programs call, consider the next example instead of using UI alone.

## 4. Training artifact versus inference service [Taught; PPT 579–581]

### 4.1 Why train offline

The professor shows a simple app.py then separates train_model.py and model.pkl. If every user request trains Random Forest again, latency is unpredictable, results may differ, and unnecessary compute is consumed. Train once on approved data, evaluate, save artifact and load approved artifact for serving. Retraining occurs as a separate governed lifecycle step.

```mermaid
flowchart TD
 subgraph Offline["Offline training"]
 D["Dataset snapshot"] --> T["train.py"]
 T --> V["Validation and release gates"]
 V --> M["Saved approved artifact"]
 end
 subgraph Online["Online inference"]
 R["New request"] --> P["preprocess.py / pipeline"]
 P --> I["Loaded model predicts"]
 I --> O["postprocess.py"]
 O --> J["Response"]
 end
 M --> I
```

PPT layout preserved:
```text
ML-Model-Container/
  model.pkl
  train.py
  app.py
  preprocess.py
  postprocess.py
  requirements.txt
  Dockerfile
  config.yaml
```

Not all files must be deployed to inference image. train.py can remain in training repository, data outside image, preprocessing can be inside saved pipeline. Large model artifacts may be loaded from approved storage at startup rather than embedded. Pin artifact version/checksum, readiness only after load. Avoid hidden transformations in HTTP handler.

### 4.2 Artifact formats — what they contain

| Extension | Common use | Important qualification |
|---|---|---|
| .pkl / joblib | Python/scikit-learn serialized estimator or pipeline | Version-sensitive; only load trusted artifacts, pickle can execute code |
| .pt / .pth | PyTorch checkpoint or state dictionary | Architecture and loading method matter |
| .h5 | HDF5-based model/weights in some Keras workflows | Exact format depends on save method |
| .onnx | Open Neural Network Exchange graph and parameters | Interchange/inference across supported runtimes, not exclusive to GNNs |

Saving model is not saving the full environment or all original training records. Registry metadata records artifact digest, version, feature schema, training dataset, dependencies, metrics and approval status. Use framework-compatible runtime and verify output parity. ONNX export is not knowledge distillation; converting representation does not automatically make student model smaller or more accurate.

## 5. Practical B — Iris Random Forest through FastAPI [Taught pp.21–23; related P8]

**Question:** How can a client send four flower measurements and receive class name without knowing Python training implementation?

Given Iris dataset, four features (sepal length, sepal width, petal length, petal width in cm), three classes (0 setosa, 1 versicolor, 2 virginica). Train offline and expose model inference via HTTP POST. Exact code below supplementary equivalent.

train.py:
```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

iris = load_iris()
Xtr,Xte,ytr,yte = train_test_split(
    iris.data, iris.target, test_size=.2,
    stratify=iris.target, random_state=42)
model = RandomForestClassifier(n_estimators=100,random_state=42)
model.fit(Xtr,ytr)
print('held-out accuracy:',accuracy_score(yte,model.predict(Xte)))
joblib.dump(model,'model.pkl')
```

Iris has 150 samples, so 120 train, 30 held-out in this split. Train once, print measured score when executed, save fitted estimator. For production require separate approval and full release gates (Session 12/13). The synthetic demonstration saves regardless of score for teaching, not deployment approval.

app.py:
```python
from fastapi import FastAPI
from pydantic import BaseModel, Field
import numpy as np
import joblib

app = FastAPI()
model = joblib.load('model.pkl')  # trusted local artifact only
classes = ['setosa','versicolor','virginica']

class Flower(BaseModel):
    sepal_length: float = Field(gt=0)
    sepal_width: float = Field(gt=0)
    petal_length: float = Field(gt=0)
    petal_width: float = Field(gt=0)

@app.get('/health')
def health():
    return {'status':'ok','version':'iris-demo-v1'}

@app.post('/predict')
def predict(f: Flower):
    x = np.array([[f.sepal_length,f.sepal_width,
                   f.petal_length,f.petal_width]])
    idx = int(model.predict(x)[0])
    return {'class_id':idx,'class_name':classes[idx],
            'model_version':'iris-demo-v1'}
```

Input shape [1,4] = one observation four features in training order. JSON object becomes validated fields, then array, model returns array of predicted class IDs, int converts NumPy scalar to ordinary serializable Python int, lookup returns readable name. This is preprocessing and postprocessing concept in one simple example. Real production add strict finite/range/schema checks, auth, request IDs, logging, provenance and failure handling; example does not implement all of these.

requirements.txt:
```text
fastapi
uvicorn
numpy
scikit-learn
joblib
```

Install and train in compatible environment first. Freeze exact tested dependencies before building.

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py model.pkl ./
EXPOSE 8000
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8000"]
```

```bash
python train.py
docker build -t iris-model:demo .
docker run --rm -p 127.0.0.1:8000:8000 iris-model:demo
curl -X POST http://localhost:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{"sepal_length":5.1,"sepal_width":3.5,"petal_length":1.4,"petal_width":0.2}'
```

Illustrative expected response shape: {"class_id":0,"class_name":"setosa","model_version":"iris-demo-v1"}. This is a typical setosa input, not an executed result. FastAPI is framework, Uvicorn ASGI server, HTTP the transport interface, REST an architectural style. GET /health retrieves status; POST /predict submits payload. A POST prediction does not necessarily change business state; separate policy action from score.

```mermaid
sequenceDiagram
 participant C as Client
 participant A as FastAPI
 participant P as Preprocessing
 participant M as Loaded model
 participant O as Postprocessing
 C->>A: POST JSON measurements
 A->>P: Validate named fields
 P->>M: Numeric array shape 1 by 4
 M->>O: Class index
 O->>A: Class name and version
 A-->>C: JSON prediction
```

A program can call same API from a web frontend, mobile app or gateway regardless of training language. gRPC is another serving option, commonly using typed service definitions and efficient serialized messages; choose based on client compatibility, latency, streaming and operational tooling. No protocol is automatically best.

## 6. Practical C — Flask, GitHub and Render [Taught pp.23–29; P10]

**Problem:** local app works on laptop, but third-party client needs a remotely reachable API. We need hosting separate from code storage.

GitHub stores version-controlled source and optionally approved small artifacts. Render is a hosting platform which can build/run a web service from repository. Flask provides Python HTTP route handling. Gunicorn is a production-style WSGI server on supported environments, not a GitHub tool. Streamlit provides interactive UI; can itself be hosted. These are different roles, not competing equivalents.

```mermaid
flowchart TD
 D["Developer trains churn model"] --> R["GitHub repository: app, requirements, approved artifact"]
 R --> H["Hosting service builds and starts app"]
 H --> F["Flask API on assigned host and port"]
 C["External authorized client"] -->|"POST JSON"| F
 F --> M["Model predicts churn"]
 M --> F
 F -->|"JSON response"| C
```

Class uses customer churn, fields including gender, dependents, phone service, monthly charges, total charges. Exact encoding must match training: do not replace categories with guessed numbers. Existing [P10 lab reference](MLOPS-PRACTICALS.md) contains corrected pipeline with raw categories and fitted preprocessing. Use it for detailed code. Managerial reason: separate code ownership, reproducible build and runtime hosting. A public URL is not permission to expose customer information. Protect endpoint with authentication/authorization, TLS, rate limiting, monitoring, secret management and approved data handling.

Illustrative hosting build/start configuration:
```bash
pip install -r requirements.txt
gunicorn --bind 0.0.0.0:$PORT app:app
```

The hosting provider supplies port environment variable in this example; use actual platform configuration. A Procfile is one possible convention, not universally required. No claim about current free plan or actual deployment performed. Test locally and in staged environment, then publish only after gates.

## 7. Kubernetes: from one container to reliable fleet [Taught; PPT 583–592]

### 7.1 Motivation: one instance is not enough

One model API container handles 100 requests/s at approved latency. Demand rises to 250/s. A crash takes service offline. Manually starting containers on many servers and changing clients' addresses is operationally difficult. Kubernetes provides declarative workload orchestration: desired replicas, scheduling, network service, health/restarts, rolling updates and autoscaling.

Kubernetes originated at Google and is an open-source CNCF project (PPT p.583). It works with compatible OCI images and CRI runtimes such as containerd or CRI-O; Docker can build images without Docker Engine necessarily running on Kubernetes nodes. Kubernetes may run on-premises or in cloud, not exclusively cloud.

### 7.2 Vocabulary and abstraction layers

| Resource | What it represents |
|---|---|
| Cluster | Managed set of control plane and worker nodes |
| Node | Machine (VM or physical) that can run workloads |
| Container | Running application instance |
| Pod | Smallest deployable unit; one or more tightly coupled containers sharing network and configured volumes |
| ReplicaSet | Maintains desired count of matching Pods |
| Deployment | Manages ReplicaSets, rollout and desired Pod template |
| Service | Stable network identity/routing to suitable Pods |
| Namespace | Logical grouping/isolation boundary for resources; not complete security alone |
| ConfigMap/Secret | Externalized configuration / sensitive configuration (secure handling still needed) |

A Pod is not an image, and a Deployment is not a running container. Pods are disposable and can receive new IP addresses. A Service provides stable address/name so clients do not need to track Pod replacement. A Pod with two containers shares Pod IP/ports and can share mounted volumes; put tightly coupled sidecars together, not unrelated services just because they communicate.

```mermaid
flowchart TD
 D["Deployment: desired 3 replicas"] --> RS["ReplicaSet"]
 RS --> P1["Pod 1: model container"]
 RS --> P2["Pod 2: model container"]
 RS --> P3["Pod 3: model container"]
 S["Service: stable name / address"] --> P1
 S --> P2
 S --> P3
 U["Client"] --> S
```

### 7.3 Control plane and workers

```mermaid
flowchart TD
 K["kubectl / automation client"] --> API["API server"]
 subgraph CP["Control plane"]
 API <--> ET["etcd: cluster state"]
 CM["Controller manager: reconcile"] --> API
 SCH["Scheduler: choose feasible node"] --> API
 end
 API <--> KL1["Node 1 kubelet"]
 API <--> KL2["Node 2 kubelet"]
 KL1 --> RT1["Container runtime"] --> P1["Pods on node 1"]
 KL2 --> RT2["Container runtime"] --> P2["Pods on node 2"]
 NET["Service networking / kube-proxy or equivalent"] --> P1
 NET --> P2
```

API server is entry point and persists cluster state via etcd. Controllers and scheduler normally read/write through API server, not directly etcd. Controller manager runs reconciliation loops; Deployment and ReplicaSet controllers create/maintain intended replicas. Scheduler chooses feasible node based on requests, constraints and policies; does not execute containers. Kubelet on selected node cooperates with container runtime to start/monitor containers. Networking components implement Service reachability. kubectl is a client, not inherently a worker-node component (clarification to PPT p.591).

### 7.4 End-to-end scheduling trace

Given Deployment desired replicas=2, initially no Pods:
1. kubectl apply submits manifest to API server.
2. API validation and persistence record desired state.
3. Deployment controller creates ReplicaSet; ReplicaSet creates two Pod objects.
4. Scheduler observes unscheduled Pods and selects nodes.
5. Kubelet on each selected node pulls image and starts container.
6. Readiness probe passes when service can accept traffic.
7. Service selects matching ready Pods.
8. If one Pod disappears, controller creates replacement to restore desired count.

Not every Pod immediately runs. If no node can satisfy requests/affinity/GPU requirements, it remains Pending; inspect events. If container starts but fails repeatedly, diagnose logs and configuration; restart alone may not cure root cause. Cross-reference Cloud Computing Kubernetes requests/limits concepts.

### 7.5 Capacity and horizontal scaling — complete question

**Given:** two replicas each sustain 100 req/s at target latency under measured load. Expected 250 req/s.
**Ask:** minimum replicas under simplistic additive capacity, then with target utilization 70%.

Raw minimum ceil(250/100)=3. With headroom, effective per-replica capacity=70; ceil(250/70)=4. This assumes independent replicas and no bottleneck in shared database/feature store, balanced traffic and representative workload. Measure actual end-to-end performance. HPA can adjust replicas using metrics (CPU, memory or configured custom/external metrics), not simply every incoming request. Resource requests support scheduling; CPU limits throttle, memory limits can lead to OOM termination. Autoscaling takes time, including image pull and model warm-up; set min/max replicas and capacity plan.

**High availability is not guaranteed by Kubernetes.** Use replicas across failure domains, readiness checks, adequate resource capacity, resilient dependencies, safe rollout and tested backup/restore. Disaster recovery includes data/artifact/config recovery, not just restarting containers. RTO = target recovery time; RPO = tolerable data-loss window.

## 8. Practical D — Kubernetes YAML and Minikube [Taught; PPT 593–594]

The PPT shows a Pod manifest with nginx image and Deployment with two replicas. Its simplified Deployment omits required selector for apps/v1; complete teaching version below makes selector match template label. The lecture references separate files named Code - Session 13 - minikube - kubernetes and Session 13 - Kubernetes Basics (MiniKube).docx, even though the lecture is Session 15.

### 8.1 Pod manifest
```yaml
apiVersion: v1
kind: Pod
metadata:
  name: my-pod
spec:
  containers:
    - name: my-cont
      image: nginx:latest
```
Apply: kubectl apply -f pod-definition.yaml. This creates one Pod, not a Deployment. Use pinned tested image in production. A standalone Pod may restart its container but is not replaced by a Deployment controller if deleted.

### 8.2 Deployment plus Service for Iris API

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: iris-api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: iris-api
  template:
    metadata:
      labels:
        app: iris-api
    spec:
      containers:
        - name: iris-api
          image: iris-model:demo
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 8000
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 5
          resources:
            requests:
              cpu: "250m"
              memory: "256Mi"
            limits:
              cpu: "1"
              memory: "512Mi"
---
apiVersion: v1
kind: Service
metadata:
  name: iris-api
spec:
  selector:
    app: iris-api
  ports:
    - port: 8000
      targetPort: 8000
  type: ClusterIP
```

Walkthrough: apiVersion/kind identify object schema, metadata names resource, replicas desired Pod count, selector identifies managed Pods, template creates matching labels and containers. Service selector independently locates endpoints; port is service port, targetPort is app port. Requests/limits and probe values are illustrative, not measured model requirements. Readiness prevents unready Pods receiving ordinary service traffic; production may need startup/liveness probes and robust dependency checks. ClusterIP is cluster-internal, not internet exposure.

```bash
minikube start
minikube image load iris-model:demo
kubectl apply -f deployment.yaml
kubectl rollout status deployment/iris-api
kubectl get pods -l app=iris-api
kubectl get service iris-api
kubectl port-forward service/iris-api 8000:8000
```

Run the earlier curl request in a separate terminal. Expected if healthy: two Pods eventually Running/Ready, service routes to selected ready endpoints. No execution result claimed. kubectl port-forward is local development tunnel to a selected backend, not production load balancing or sending every request to both Pods. For production use appropriate Service/Ingress/gateway, auth and TLS. A local image must be available to node runtime; in production pull approved image digest from authorized registry.

### 8.3 Rollouts, self-healing and rollback

```mermaid
flowchart TD
 A["Deployment currently v1, 2 ready Pods"] --> B["Change template to approved v2"]
 B --> C["New ReplicaSet starts v2"]
 C --> D{"Readiness and rollout guardrails pass?"}
 D -->|"Yes"| E["Gradually replace v1"]
 D -->|"No"| F["Pause / investigate / rollback"]
 E --> G["Monitor live outcome and resource signals"]
```

kubectl rollout status observes rollout; kubectl rollout undo deployment/iris-api reverts previous Pod template revision if available. It does not undo incompatible database migrations, model registry changes or external side effects. Rolling update controls replacement of replicas; canary, shadow and A/B are separate routing/evaluation strategies discussed in Session 13. Kubernetes does not automatically perform statistical model comparison.

## 9. MLOps lifecycle and CI/CD [Taught; PPT 565,595–597]

DevOps joins development and operations practices. MLOps extends this to data, experiments, training artifacts, model evaluation and ongoing outcome quality. Code can remain unchanged while model performance changes because data or relationships evolve. LLM/RAG systems also need versioned prompts, retrieval indexes, policies, models, evaluation sets and tools.

```mermaid
flowchart TD
 A["Code, data and configuration versions"] --> CI["CI: tests and build checks"]
 CI --> T["Training / candidate generation"]
 T --> E["Offline evaluation and acceptance gates"]
 E --> R["Register approved artifact"]
 R --> B["Build and scan serving image"]
 B --> S["Stage and integration/load test"]
 S --> D["CD: controlled approved release"]
 D --> M["Monitor data, service, quality, outcomes"]
 M --> H["Human review and incident triage"]
 H --> A
```

CI = continuous integration, merge/check code frequently with automated tests. CD may mean continuous delivery (release-ready artifacts with approval) or continuous deployment (automatic production releases after gates). CT = continuous training, a supplementary MLOps term for repeatable retraining triggers. CT does not imply automatic approval or deployment. Trigger on verified evidence and validate with appropriate labels and tests. Session 13 explains drift is not necessarily failure. The PPT explicitly marks end-to-end DevOps demo as self-study; class briefly describes GitHub Actions workflow rather than completing a full CI/CD build.

A practical release pipeline may test data schema, train/serving consistency, unit tests, deterministic artifact loading, held-out metrics, subgroup safety, API integration, performance, vulnerability scanning, signatures/provenance and rollback readiness. Build once and promote same tested artifact rather than rebuild differently per environment. Store credentials in approved secret store, not Git repository.

## 10. DVC and MLflow — why Git alone is not sufficient [Taught pp.33–34; P3/P4]

### 10.1 Data Version Control (DVC)

**Situation:** same train.py on Monday and Friday produces different models because customer CSV changed. Git knows code version but cannot identify old dataset unless dataset version tracked. Large datasets are often unsuitable for ordinary Git history. DVC manages metadata/pointers and content-addressed data storage, alongside Git.

```mermaid
flowchart TD
 G["Git commit: code + DVC metadata"] --> P["Dataset content identifier"]
 P --> S["DVC cache / configured remote storage"]
 S --> D["Exact dataset version"]
 G --> T["Reproducible training attempt"]
 D --> T
 T --> M["Model + metrics"]
```

Illustrative commands (in a disposable practice repository):
```bash
git init
dvc init
dvc add dataset.csv
git add .dvc .dvcignore dataset.csv.dvc .gitignore
git commit -m "Track dataset version"
# Configure authorized DVC remote before using dvc push
dvc status
```

After data changes, dvc add again and commit updated pointer. With correct remote/cache and chosen Git commit, dvc pull/checkout recover associated version. DVC metadata is not raw dataset; remote access, retention and privacy need governance. DVC pipeline (dvc.yaml plus lock file) can describe stages and dependencies. See [P3 practical](MLOPS-PRACTICALS.md) for full steps.

### 10.2 MLflow tracking and registry

**Situation:** two Random Forest runs have different accuracy. Without recording dataset, code, seed, hyperparameters and metrics, cannot reproduce why.

| Run | Data version | Trees | Accuracy | Artifact |
|---|---|---:|---:|---|
| A (illustrative) | d1 | 50 | .84 | model-A |
| B (illustrative) | d1 | 100 | .86 | model-B |

Parameters = configuration chosen (tree count); metrics = measured results; artifacts = saved files/models/plots; tags/metadata identify lineage. MLflow Tracking records runs and allows comparison, registry manages model versions/aliases and governance metadata. It is not automatically a full live service observability platform. Higher accuracy alone does not authorize promotion.

```mermaid
flowchart LR
 A["Training run"] --> P["Parameters and metrics"]
 A --> F["Model artifact and lineage"]
 P --> T["MLflow tracking"]
 F --> T
 T --> C["Compare runs"]
 C --> R["Register reviewed candidate"]
 R --> D["Approved deployment"]
```

See P4 for code/UI. Class shows tracking parameters, metrics and artifacts, briefly mentions registry; full registry procedure is not taught.

## 11. Orchestration with Prefect and DAG [Taught pp.35–36; P15/P22]

A deployment consists of many tasks. A training run must not start before data ingestion/validation. An evaluation must wait for training. A candidate must not deploy before approval. Orchestration specifies dependencies and schedules tasks, observes failures and coordinates retry.

A DAG = directed acyclic graph. Vertices are tasks, directed edges specify dependencies, and no directed path returns to same task. Acyclicity permits topological execution order.

```mermaid
flowchart TD
 A["Collect data"] --> B["Validate data"]
 B --> C["Preprocess"]
 C --> D["Train"]
 D --> E["Evaluate"]
 E --> F["Register if accepted"]
 F --> G["Stage / deploy with approval"]
```

**Question:** A depends on B, B depends on C, C depends on A. Which starts? None can satisfy dependency. Correct circular design. A recurring feedback lifecycle is not a cycle within one DAG run: schedule a new run after monitoring evidence and approval. Prefect can orchestrate Python tasks/flows and retries. Not every workflow must be implemented as strictly static DAG; conceptual dependency ordering is what lecture emphasizes.

Evidently computes drift/quality reports, Prefect coordinates scheduled detection and follow-up, and MLflow records training candidates. A drift alert should trigger investigation, not automatic production replacement. P22 supports this combination; Session 13 provides PSI, delayed labels and triage theory.

## 12. API security and performance evaluation [Taught pp.34–35; P11/P13]

Authentication identifies caller; authorization controls allowed actions/resources. An API exposing models or user data should not accept every caller. Classroom discusses user ID/password and ACL (access control list). P11 covers FastAPI auth example; production use approved identity provider/token mechanism, TLS, least privilege, credential rotation and secure storage. Never hardcode passwords into source, image or client examples.

**Question:** Valid token but caller lacks model permission. Authentication succeeds, authorization fails; normally return forbidden response. Missing/invalid authentication commonly returns unauthorized. Rate limiting and input validation also protect capacity and data contracts.

Apache JMeter is named for performance tests. Configure target, request payload, virtual users/concurrency, ramp-up, run duration and assertions; record latency percentiles, throughput, errors, resource utilization. Load test compares expected workload; stress test increases beyond target to identify limits and safe failure; soak test examines long-duration stability.

Given 1,000 requests over 10 seconds, 20 fail. Throughput completed including failures=100 requests/s, successful=98/s, error rate 2%. Average latency cannot establish P95/P99; measure distribution as Session 13 describes. Compare before/after with identical workload and environment. Do not direct load tests at external services without permission.

## 13. Explainability and fairness [Taught pp.36–37; P19]

Professor shows prediction then SHAP TreeExplainer for Random Forest. A class ID alone does not explain why model predicts it. SHAP attributes difference from baseline prediction to features, in specified output units. TreeExplainer suits supported tree models.

Illustrative example [Supplement]: baseline churn probability .30; monthly charges contribution +.20, contract tenure −.10, service calls +.15. Sum=.55 if explanation is in probability space. Positive increases predicted churn, negative decreases, magnitude indicates contribution. Some explainers operate in raw score/logit space; do not add raw-score contributions directly to probability. Multiclass explanation shapes differ; choose target class and supported version.

```mermaid
flowchart LR
 A["Input record"] --> M["Tree model"]
 M --> P["Prediction"]
 A --> X["TreeExplainer"]
 M --> X
 X --> S["Baseline and per-feature attributions"]
 P --> R["Review prediction and explanation"]
 S --> R
```

SHAP is not causal proof and does not guarantee fairness. Professor also briefly shows subgroup analysis by gender/ethnicity. Illustrative fairness audit: group A 90% recall, B 70% recall, gap 20 percentage points. Need sample sizes, labels, FP rates, uncertainty and business/legal context before deciding acceptability. Examine proxies, representative data and reviewer oversight; removing sensitive column alone is insufficient. Full fairness algorithm was not demonstrated. See Session 12 subgroup evaluation and Session 13 Amazon example.

## 14. Monitoring stack and edge deployment recap [Taught pp.36–38; P21/P22]

Prometheus collects numerical time-series metrics (typically scraping instrumented endpoints); Grafana visualizes and alerts based on connected data sources. MLflow primarily tracks experiments/artifacts; Evidently examines distribution/quality; logs/traces complement metrics. These tools solve distinct tasks. Professor says deployments are necessary to see meaningful runtime behavior; local lab can teach mechanics.

```mermaid
flowchart TD
 A["Model API instances"] --> M["Metrics endpoint"]
 M --> P["Prometheus"]
 P --> G["Grafana dashboards and alerting"]
 A --> L["Logs / traces"]
 A --> S["Prediction ledger"]
 S --> E["Evidently drift / quality analysis"]
 E --> F["Prefect workflow and governed investigation"]
 F --> T["Candidate training / MLflow tracking"]
```

Edge export to ONNX briefly mentioned; instructor explicitly says teacher-student distillation was not implemented in this example. Session 13 explains distillation. Choose smaller/optimized artifact only after target-device quality, latency, memory and energy evidence. Exporting model does not guarantee runtime compatibility or performance gain.

## 15. Architect's decision framework — examination emphasis [Supplement based on closing discussion]

Start with business objective and constraints, not with a tool list.

| Requirement | Design implications |
|---|---|
| Immediate decision during user request | Online API, tight latency and fallback |
| Periodic reports or planned decisions | Batch, completion deadlines and retries |
| Continuous event processing | Streaming pipeline, lag and event-time handling |
| Offline/low network device | Edge model, constrained resources, secure sync |
| Incompatible model dependencies | Isolated images/services |
| Variable traffic and reliability needs | Replicas, readiness, autoscaling, resilient dependencies |
| Strong audit needs | Data/artifact versioning, request/outcome ledger, approval |
| Sensitive data | Auth, least privilege, minimization, encryption |
| Changing outcome relationships | Drift investigation, delayed label evaluation, governed retraining |

### 15.1 Full solved design: transaction fraud scoring

**Question:** Bank must score each card transaction before authorization, nightly generate fraud investigation report, maintain versioned model and respond to sudden traffic spikes. How design modules and data flow?

**Given:** real-time response constraint, high throughput, delayed chargeback labels, nightly reporting, regulated sensitive records.
**Solution:** separate online scoring from batch analytics. Ingest transaction events, validate schema/units and retrieve fresh features; API gateway authenticates; versioned model serving produces score; policy determines action within latency budget and approved fallback; log request/version/decision; stream events to governed storage; nightly batch creates investigation aggregates; outcome join evaluates matured chargebacks. Package API and approved artifact in image, deploy replicas with Service/readiness, HPA/capacity tests; register versions and gated rollout; monitor P95/P99, missingness, score distributions, delayed recall, fraud loss and review capacity. Human investigation verifies labels; drift alerts triaged before retraining.

```mermaid
flowchart TD
 U["Card authorization request"] --> G["Gateway: auth and validation"]
 G --> F["Fresh features"]
 F --> S["Replicated model API"]
 S --> P["Risk policy and fallback"]
 P --> R["Immediate authorization decision"]
 S --> L["Prediction ledger"]
 P --> L
 L --> Q["Event stream / governed storage"]
 Q --> B["Nightly reports"]
 C["Mature chargebacks"] --> J["Outcome join"]
 L --> J
 J --> M["Quality and business monitoring"]
 M --> T["Governed candidate training and release"]
 T --> S
```

Why not batch only? Authorization must return now. Why not retrain every transaction? Quality/approval, cost, unstable predictions. Why Kubernetes? Multiple replicas and controlled release under changing load, if operational complexity justified. Why DVC/MLflow? Reproduce dataset/model lineage. Why monitoring? Success of API does not demonstrate fraud capture.

### 15.2 Full solved design: demand forecasting

**Question:** retailer forecasts SKU demand every night to plan next day's inventory. Must finish before 5 AM, preserve historical dataset versions, and recover from failed jobs.

Choose scheduled batch, not always-on per-request inference unless separate interactive need. Ingest daily sales/inventory, validate completeness, version data, generate features, score approved model, write forecasts to durable table, publish only when quality checks pass. Prefect coordinates dependent tasks and retries. MLflow compares candidate experiments; DVC tracks snapshots. Container packages environment; Kubernetes Jobs or simpler scheduler may run batch if justified. Monitor job completion, missing SKUs, forecast residuals when actuals arrive, stockouts and excess cost. Fall back to approved prior forecast or seasonal baseline according to policy. SLA for completion matters more than millisecond request latency.

### 15.3 Full solved design: visual defect detection at factory edge

**Question:** camera must flag defective items rapidly even during connectivity interruptions. Server model too heavy.

Use compatible edge runtime and evaluate smaller/optimized model against critical defect recall and device latency. Package versioned model/preprocessing; local inference and safe fallback; upload permitted events/health when connected, avoid relying on cloud round trip for urgent decision. Central version registry, device rollout in controlled cohorts, track camera drift, false negatives and inspection outcomes. Distillation is an option, not proof of safety. Kubernetes may orchestrate centralized services, not necessarily every tiny device. Human quality engineer reviews critical cases and can switch to qualified manual process.

### 15.4 Full solved design: enterprise RAG assistant

**Question:** staff ask questions over frequently updated approved policy documents. Need safe access, repeatable releases and observable costs.

Separate document ingestion/indexing pipeline from online query service. Version sources, embedding model, index, prompt, LLM and policy. Authenticate user, authorize retrieval before exposing documents; query encoder retrieves permitted passages; model generates grounded answer; verify/cite sources and abstain/escalate if unsupported. Batch or event-driven indexing based on freshness requirement; online serving for user questions. Package and deploy service with independent scaling if justified. Monitor retrieval freshness, empty searches, groundedness, latency, tokens/cost and user outcomes. Evaluate frozen access/policy cases before staged release. Correct stale index or prompt before assuming retraining. This expands the class's brief discussion that MLOps applies to LLM/RAG as well.

## 16. Exam questions and worked answers

**Q1.** Application runs in dev but fails in production due to library mismatch. Answer: package compatible runtime/dependencies in versioned image, promote same tested image, verify host/external contracts. VM also possible; container not magic platform independence.

**Q2.** Distinguish Dockerfile, image, container and registry. Answer: recipe, built artifact, running instance, artifact distribution store respectively. One image can instantiate many containers.

**Q3.** Why separate train.py and app.py? Answer: offline training produces approved artifact; inference loads it once, provides predictable low-latency response, independent versioning and review.

**Q4.** A frontend needs Node and model needs Python. Should every image contain Node, Python and MySQL? Answer: not necessarily; isolate services where dependency/scale boundaries justify, connect via explicit contracts; managed DB possible.

**Q5.** 250 req/s, each replica handles 100/s, target utilization 70%. Answer: ceil(250/70)=4 replicas assuming additive capacity. Validate shared dependencies and headroom.

**Q6.** Pod Pending with insufficient CPU despite other Pods idle. Answer: scheduler uses resource requests and constraints, not simply instantaneous idle CPU; inspect events, adjust justified requests/capacity.

**Q7.** Model container crashes and Deployment replicas=2. Answer: kubelet may restart failed container; controllers replace missing Pods; investigate root cause, readiness and service impact. Does not guarantee zero downtime.

**Q8.** Why Service rather than using Pod IP? Answer: Pods are replaceable; Service provides stable discovery/routing to matching ready endpoints.

**Q9.** DVC vs MLflow vs Git. Answer: data snapshots/pointers, experiment/artifact tracking, source/version history. Integrate lineage; none alone guarantees reproducibility.

**Q10.** Pipeline has cyclic dependencies. Answer: no valid topological task order; redesign DAG, use new scheduled runs for feedback lifecycle.

**Q11.** Drift report signals change; retrain and auto deploy? Answer: investigate data/quality/business effects, repair source/policy if needed, train candidate only when supported, evaluate release gates and stage.

**Q12.** 99.9% HTTP success but model produces harmful outcomes. Answer: service health is distinct from model quality, calibration, safety and business effect. Monitor all layers.

**Q13.** Show deployment of model on public URL. Answer: repository contains versioned code/artifact; hosting builds/runs API; client sends validated JSON; auth, monitoring and rollback needed. GitHub repo is not live model endpoint.

**Q14.** SHAP positive contribution for salary. Does salary cause default? Answer: attribution describes model behavior relative to baseline, not causal evidence. Verify output units, data and fairness.

**Q15.** Batch versus streaming for sensor alerts. Answer: choose streaming or edge for immediate event-driven alerts; batch for periodic summaries. Specify latency, freshness, network reliability and fallback.

## 17. Practical-reference map and coverage audit

The previously supplied sheets are directly relevant to this lecture. Read targeted sections rather than resending them.

| Classroom topic | Existing practical |
|---|---|
| DVC | P3 |
| MLflow | P4 |
| Dockerfile | P6 |
| FastAPI / Iris serving | P8 |
| Streamlit | P9 |
| Flask and Render | P10 |
| API access control | P11 |
| API performance | P13 |
| Prefect | P15 |
| SHAP | P19 |
| Prometheus/Grafana | P21 |
| Evidently + Prefect | P22 |

[Open full practical master](MLOPS-PRACTICALS.md).

| Source | Coverage |
|---|---|
| PPT 558–565, transcript pp.2–8 | Deployment evolution, packaging, serving, orchestration and MLOps; sections 0–1,9 |
| PPT 566–577, transcript pp.8–20 | Singer analogy, Docker, architecture, setup, Dockerfile/requirements, Streamlit; sections 2–3 |
| PPT 578–581, transcript pp.20–29 | Artifact formats, offline training, Iris/FastAPI and Flask/Render; sections 4–6 |
| PPT 582–594, transcript pp.29–32 | K8s components, scheduler, replica manifests, Minikube; sections 7–8 |
| PPT 595–597 | CI/CD lifecycle and DevOps demo explicitly self-study; section 9 |
| Transcript pp.33–38 | DVC, MLflow, ACL, JMeter, Prefect, Evidently, SHAP, fairness, ONNX and monitoring; sections 10–14 |
| Transcript pp.39–40 | Managerial design exam guidance; sections 15–16 |

**Missing references:** highest priority is PPT p.594's separate Minikube code and Kubernetes Basics (MiniKube).docx; these are not among twelve DATA303 sheets received. If available, attach original Kubernetes demonstration and end-to-end DevOps workflow/video notes only if needed for exact reproduction. Instructor also mentions environment verification/freezing scripts; original files useful if not included in existing practicals. No need to resend P3/P4/P6/P8/P9/P10/P11/P13/P15/P19/P21/P22. Session 14 deferred, awaiting matching transcript; official slides available. Session 13 canary/A/B/blue-green follow-up not explicitly revisited in this recording. Examples and diagrams in this chapter are not runtime/browser tested; no actual infrastructure created or cloud deployment performed.
