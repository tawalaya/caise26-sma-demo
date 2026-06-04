#! /bin/sh

kind delete cluster --name caise-demo

docker rmi charge-worker:0.1.0