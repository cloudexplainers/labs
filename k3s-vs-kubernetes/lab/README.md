# K3s vs Kubernetes Lab Files

These are the exact YAML manifests used to compare K3s (`v1.37.4+k3s1`) and standard Kubernetes built with `kubeadm` (`v1.37.4` + Flannel) on two identical Ubuntu 24.04 servers (2 vCPUs, 3 GB RAM each).

## Files

- `app.yaml` — One `Deployment` (a minimal Python HTTP server that returns its pod hostname), one `Service`, and one `Ingress` (`ingressClassName: traefik`). Applied unchanged to both clusters.
- `traefik-ingress.yaml` — Minimal Traefik v3 ingress controller with `IngressClass: traefik` binding port 80 on the node, applied to the `kubeadm` cluster to show that `app.yaml` does not change.

## Try It Yourself

On your **K3s** server:
```bash
curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION=v1.37.4+k3s1 sh -
sudo k3s kubectl apply -f app.yaml
curl -i http://127.0.0.1/
```

On your **kubeadm** server (Ubuntu 24.04, after installing `containerd`, `kubelet`, `kubeadm`, `kubectl` `v1.37.4`):
```bash
sudo kubeadm init --kubernetes-version=v1.37.4 --pod-network-cidr=10.244.0.0/16
kubectl taint nodes --all node-role.kubernetes.io/control-plane-
kubectl apply -f https://github.com/flannel-io/flannel/releases/latest/download/kube-flannel.yml
kubectl apply -f app.yaml
curl -i http://127.0.0.1/          # Connection refused: no ingress controller yet
kubectl apply -f traefik-ingress.yaml
curl -i http://127.0.0.1/          # HTTP 200 OK — app.yaml did not change
```
