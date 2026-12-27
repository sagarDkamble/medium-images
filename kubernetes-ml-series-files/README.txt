Kubernetes for Data Scientists (Parts 1-3) - project files

ipl-k8s/train/      training script, Dockerfile (image ipl-train:1.0)
ipl-k8s/serve/      FastAPI app with the model baked in (images ipl-api:v1, v2)
ipl-k8s/server/     the same app, model loaded from MODEL_PATH (ipl-server:1.0)
ipl-k8s/mlflow/     MLflow server image (mlflow-server:3.18.2)
ipl-k8s/part1/      Part 1: ipl-api.yaml and match.json
ipl-k8s/k8s/        Part 2 (00-07, traefik.yaml) and Part 3 (10-16) manifests
ipl-k8s/ipl-chart/  Helm chart + staging-values.yaml (Part 3)
ipl-k8s/debug/      five broken ML workloads for the debugging section

The data is not included: see train/data/README.txt.
mlflow-db.env holds a DEMO password only. Never commit real secrets.
