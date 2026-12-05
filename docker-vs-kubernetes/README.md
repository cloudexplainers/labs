# Docker vs Kubernetes: What's the Difference?

Video: https://youtu.be/EubJWKwA_zA  
Written version: https://cloudexplainers.com/docker-vs-kubernetes-what-s-the-difference/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/laptop/Dockerfile`](lab/laptop/Dockerfile)
- [`lab/server1/Dockerfile`](lab/server1/Dockerfile)
- [`lab/steps/cluster.yaml`](lab/steps/cluster.yaml)
- [`lab/steps/deployment-v2.yaml`](lab/steps/deployment-v2.yaml)
- [`lab/steps/deployment.yaml`](lab/steps/deployment.yaml)
- [`lab/steps/myapp/Dockerfile`](lab/steps/myapp/Dockerfile)
- [`lab/steps/myapp/app.py`](lab/steps/myapp/app.py)
- [`lab/steps/myapp2/app.py`](lab/steps/myapp2/app.py)
- [`lab/steps/service.yaml`](lab/steps/service.yaml)

## Commands, in the order the video runs them

### Docker: your app in a box

```sh
# dev@server1:~/myapp$
ls
cat Dockerfile
docker build -t myapp:1.0 .
docker run -d --name myapp -p 8080:8080 --restart unless-stopped myapp:1.0
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
curl localhost:8080
curl localhost:8080/crash
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
docker inspect -f '{{.RestartCount}}' myapp
```

### Where Docker alone stops

```sh
# dev@server1:~/myapp$
grep -n '^VERSION' app.py
docker build -q -t myapp:2.0 .
docker rm -f myapp && docker run -d --name myapp -p 8080:8080 --restart unless-stopped myapp:2.0
# dev@laptop:~/myapp$
for i in $(seq 60); do curl -s -m 1 server1:8080/v || printf x; sleep 0.1; done; echo
docker stop server1
curl -sS -m 5 server1:8080
docker start server1
curl -s server1:8080
```

### Kubernetes: a cluster and a list

```sh
# dev@laptop:~/myapp$
cat cluster.yaml
time kind create cluster --config cluster.yaml
kubectl get nodes
```

### The same image, no Docker inside

```sh
# dev@laptop:~/myapp$
docker build -q -t myapp:1.0 .
kind load docker-image myapp:1.0 --name lab
kubectl get nodes -o custom-columns=NODE:.metadata.name,RUNTIME:.status.nodeInfo.containerRuntimeVersion
docker exec lab-worker which docker containerd
```

### Your list: three copies

```sh
# dev@laptop:~/myapp$
cat deployment.yaml
cat service.yaml
kubectl apply -f deployment.yaml -f service.yaml
kubectl get pods -o custom-columns=POD:.metadata.name,STATUS:.status.phase,NODE:.spec.nodeName
for i in 1 2 3 4 5 6; do curl -s lab-worker:30080; done
```

### When a copy breaks

```sh
# dev@laptop:~/myapp$
kubectl delete pod myapp-67b5f6f89c-j7fvs
kubectl get pods
curl -s lab-worker:30080/crash
kubectl get pods
kubectl scale deployment myapp --replicas=5
kubectl get pods -o custom-columns=POD:.metadata.name,STATUS:.status.phase,NODE:.spec.nodeName
```

### A new version, the Kubernetes way

```sh
# dev@laptop:~/myapp$
kind load docker-image myapp:2.0 --name lab
grep image: deployment.yaml
kubectl apply -f deployment.yaml
for i in $(seq 120); do curl -s -m 1 lab-worker:30080/v || printf x; sleep 0.1; done; echo
kubectl rollout status deployment/myapp
```

### When a machine dies

```sh
# dev@laptop:~/myapp$
kubectl get pods -o custom-columns=POD:.metadata.name,STATUS:.status.phase,NODE:.spec.nodeName
docker stop lab-worker2
for i in $(seq 60); do curl -s -m 1 lab-worker:30080/v || printf x; sleep 0.5; done; echo
time kubectl wait --for=condition=Ready=Unknown node/lab-worker2 --timeout=180s
kubectl get nodes
for i in 1 2 3 4; do curl -s lab-worker:30080; done
time kubectl rollout status deployment/myapp
kubectl get pods -o custom-columns=POD:.metadata.name,STATUS:.status.phase,NODE:.spec.nodeName
kubectl get pods
```

### What Kubernetes costs

```sh
# dev@laptop:~/myapp$
kubectl get pods -n kube-system -o custom-columns=POD:.metadata.name,NODE:.spec.nodeName
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
