# Kubernetes Deployment Guide

This guide uses **Minikube**, but the same manifests work on Docker Desktop's
built-in Kubernetes with minor tweaks (skip the `minikube docker-env` step).

## 1. Start the cluster

```bash
minikube start --cpus=4 --memory=4096
kubectl get nodes
```

## 2. Build the backend image inside the cluster's Docker daemon

```bash
eval $(minikube docker-env)
docker build -t student-result-backend:latest ./backend
```
This lets Kubernetes find the image locally without needing a registry push.

## 3. Apply manifests (order matters)

```bash
kubectl apply -f kubernetes/secret.yaml
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/mysql-deployment.yaml
kubectl rollout status deployment/srms-mysql

kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
kubectl apply -f kubernetes/hpa.yaml
```

## 4. Verify

```bash
kubectl get pods
kubectl get svc
kubectl get hpa
```

Access the app:
```bash
minikube service student-result-backend-service --url
```

## 5. Load-test the Horizontal Pod Autoscaler (optional demo)

```bash
kubectl run -i --tty load-generator --rm --image=busybox --restart=Never -- \
  /bin/sh -c "while true; do wget -q -O- http://student-result-backend-service/; done"
```
Watch scaling in real time:
```bash
kubectl get hpa student-result-backend-hpa --watch
```
The HPA targets 60% average CPU utilization and scales the deployment
between 2 and 6 replicas.

## 6. Enable metrics-server (required for HPA to read CPU usage)

```bash
minikube addons enable metrics-server
```

## 7. Clean up

```bash
kubectl delete -f kubernetes/hpa.yaml
kubectl delete -f kubernetes/service.yaml
kubectl delete -f kubernetes/deployment.yaml
kubectl delete -f kubernetes/mysql-deployment.yaml
kubectl delete -f kubernetes/configmap.yaml
kubectl delete -f kubernetes/secret.yaml
minikube stop
```

## Notes on Prometheus/Grafana in Kubernetes

For a full in-cluster monitoring stack, the community
`kube-prometheus-stack` Helm chart is recommended over hand-rolled manifests.
For this project's scope, running Prometheus/Grafana via Docker Compose
(pointed at the Kubernetes NodePort service) is sufficient to demonstrate
monitoring during a viva/demo.
