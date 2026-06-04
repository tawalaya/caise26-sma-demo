#! /bin/sh

set -e

docker build -t charge-worker:0.1.0 .
kind load --name caise-demo docker-image charge-worker:0.1.0 
kubectl apply -f deploy.yaml