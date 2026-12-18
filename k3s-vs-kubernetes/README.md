# K3s vs Kubernetes: What's the Difference?

Video: https://youtu.be/41VqkoE9VTU  
Written version: https://cloudexplainers.com/k3s-vs-kubernetes-what-s-the-difference/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/README.md`](lab/README.md)
- [`lab/app.yaml`](lab/app.yaml)
- [`lab/traefik-ingress.yaml`](lab/traefik-ingress.yaml)

## Commands, in the order the video runs them

### Introduction

```sh
# dev@k3s-node:~$
kubectl apply -f app.yaml
curl -i http://127.0.0.1/
# dev@k8s-node:~$
curl -i http://127.0.0.1/
```

### Installing both

```sh
curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION=v1.37.4+k3s1 sh -
# dev@k3s-node:~$
kubectl get nodes
# dev@k8s-node:~$
kubectl get nodes
kubectl apply -f kube-flannel.yml
kubectl taint nodes --all node-role.kubernetes.io/control-plane-
```

### Why only one answered

```sh
# dev@k3s-node:~$
kubectl get pods -A
# dev@k8s-node:~$
kubectl get pods -A
kubectl get ingressclass
kubectl apply -f traefik-ingress.yaml
curl -i http://127.0.0.1/
diff -s k3s/app.yaml k8s/app.yaml
```

### What it costs to run

```sh
# dev@k3s-node:~$
ps -eo pid,rss,comm --sort=-rss | head -n 7
# dev@k8s-node:~$
ps -eo pid,rss,comm --sort=-rss | head -n 10
ls -lh state.db  # vs /var/lib/etcd/member/snap/db
```

### Stopping K3s live

```sh
sudo systemctl stop k3s && systemctl is-active k3s
# dev@k3s-node:~$
kubectl get pods
# Live curl loop (. = 200 OK, x = fail)
sudo pkill -9 -x python3
# Live curl loop (. = 200 OK, x = fail)
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
