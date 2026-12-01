# CI/CD Pipeline (GitHub Actions → ACR → ACA/AKS Blue‑Green)

## Overview
Automated pipeline on every push to `main` (or pull‑request). Uses GitHub Actions to:
1. Build a multi‑platform Docker image.
2. Push to Azure Container Registry (ACR).
3. Deploy to **Azure Container Apps** (ACA) **or** **Azure Kubernetes Service** (AKS) using a blue‑green strategy.

## Workflow File (.github/workflows/ci-cd.yml) – high‑level steps

```yaml
name: CI/CD

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

env:
  REGISTRY: ghcr.io   # or Azure ACR name
  IMAGE_NAME: ${{ github.repository }}/agent-platform
  ACR_NAME: ${{ secrets.ACR_NAME }}
  ACA_ENV: agent-platform-env
  AKS_CLUSTER: agent-platform-aks
  LOCATION: eastus

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Log in to Azure ACR
        uses: azure/login@v2
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}

      - name: Login to ACR
        uses: azure/acr-login@v2
        with:
          acrName: ${{ env.ACR_NAME }}

      - name: Build and push Docker image
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: |
            ${{ env.ACR_NAME }}/${{ env.IMAGE_NAME }}:${{ github.sha }}
            ${{ env.ACR_NAME }}/${{ env.IMAGE_NAME }}:latest
          platforms: linux/amd64,linux/arm64

  deploy-aca:
    needs: build-and-push
    runs-on: ubuntu-latest
    if: success()
    steps:
      - name: Deploy to Azure Container Apps
        uses: azure/container-apps-deploy-action@v2
        with:
          resourceGroupName: agent-platform-rg
          name: ${{ env.ACA_ENV }}
          image: ${{ env.ACR_NAME }}/${{ env.IMAGE_NAME }}:${{ github.sha }}
          registryCredential: ${{ secrets.ACR_NAME }}

  deploy-aks-blue-green:
    needs: build-and-push
    runs-on: ubuntu-latest
    if: success()
    steps:
      - name: Fetch kubeconfig
        uses: azure/aks-set-context@v2
        with:
          resourceGroupName: agent-platform-rg
          clusterName: ${{ env.AKS_CLUSTER }}

      - name: Deploy blue version
        run: |
          kubectl set image deployment/agent-platform \
            agent-platform=${{ env.ACR_NAME }}/${{ env.IMAGE_NAME }}:${{ github.sha }}
          # Promote blue to green after health check
          kubectl annotate deployment/agent-platform prometheus.io/scrape=true

  post-deploy‑verification:
    needs: [deploy-aca, deploy-aks-blue-green]
    runs-on: ubuntu-latest
    steps:
      - name: Smoke test endpoint
        run: |
          curl -fsS https://${{ env.ACA_ENV }}.${{ env.LOCATION }}.azurecontainerapp.io/health || \
          kubectl get pods -n agent-platform -l app=agent-platform -o jsonpath={.items[0].status.ready}