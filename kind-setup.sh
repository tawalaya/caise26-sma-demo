#! /bin/sh

kind create cluster --name caise-demo --config kind-config.yaml

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add kepler https://sustainable-computing-io.github.io/kepler-helm-chart 
helm repo add camunda https://helm.camunda.io
helm repo update

helm install prometheus prometheus-community/kube-prometheus-stack \
    --namespace monitoring \
    --create-namespace \
    --set prometheus.prometheusSpec.scrapeInterval=5s \
    --set prometheus.prometheusSpec.scrapeTimeout=1s \
    --set prometheus.service.nodePort=30990 \
    --set prometheus.service.type=NodePort \
    --set grafana.service.nodePort=30989 \
    --set grafana.service.type=NodePort \
    --wait

helm install kepler kepler/kepler \
    --namespace kepler \
    --create-namespace \
    --set serviceMonitor.enabled=true \
    --set serviceMonitor.labels.release=prometheus

helm install kepler kepler/kepler --version 0.6.1 --namespace kepler --create-namespace \
    --set modelServer.enabled=true \
    --set serviceMonitor.enabled=true \
    --set serviceMonitor.labels.release=prometheus

helm upgrade --install metrics-server metrics-server/metrics-server --set args="{--kubelet-insecure-tls}" -n kube-system

GRAFANA_PWD=$(kubectl get secret -n monitoring prometheus-grafana -o jsonpath="{.data.admin-password}" | base64 --decode)

helm install camunda camunda/camunda-platform \
  --set orchestration.exporters.rdbms.enabled=true \
  --set-string 'orchestration.env[0].name=CAMUNDA_PERSISTENT_SESSIONS_ENABLED' \
  --set-string 'orchestration.env[0].value=false' \
  -f camunda-minimal.yaml \
  -n orchestration \
  --create-namespace

kubectl patch svc camunda-zeebe-gateway -n orchestration -p '{"spec":{"ports":[{"port":8080,"nodePort":30987},{"port":26500,"nodePort":30988}]}}'

echo "Grafana http://localhost:3000  admin password: $GRAFANA_PWD"
echo "Access Camunda Operate http://localhost:8080  admin password: demo"