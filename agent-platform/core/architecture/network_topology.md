# Network Topology (Azure)

## Virtual Network
- **Name**: `agent-platform-vnet`
- **Address space**: `10.0.0.0/16`
- **Location**: `East US 2`

## Subnets
| Subnet | CIDR | Purpose |
|--------|------|---------|
| `subnet-control` | `10.0.1.0/24` | AKS control plane, bastion |
| `subnet-apps` | `10.0.2.0/24` | Azure Container Apps, Web App |
| `subnet-wallets` | `10.0.3.0/24` | Wallet service instances (isolated) |
| `subnet-data` | `10.0.4.0/24` | Database servers (MySQL, PostgreSQL) |

## Network Security Groups (NSG)
- **Inbound**:
  - Port 443 (HTTPS) from `Internet` to App Gateway.
  - Port 22 (SSH) restricted to corporate IP range.
  - Custom port 8080 from `AzureLoadBalancer` for internal health checks.
- **Outbound**:
  - Allow all to Internet.
  - Deny outbound to `10.0.0.0/16` except through NAT.

## Private DNS Zone
- **Zone**: `privatelink.azure.com`
- **Records**:
  - `api.agent-platform.privatelink.azure.com` → Internal Load Balancer VIP.
  - `agents.agent-platform.privatelink.azure.com` → AKS service.

## Application Gateway + WAF
- **Tier**: `Standard_v2`
- **WAF mode**: `Prevention`
- **Rules**:
  - OWASP 3.2 default rule set.
  - Custom rule: block requests to `/admin` without bearer token.
- **Backend pools**:
  - `app-poll` pointing to Azure Container Apps.
  - `aks-poll` pointing to AKS service endpoints.

## Private Endpoints
- MySQL/PostgreSQL servers exposed only via Private Endpoints in `subnet-data`.
- Azure Key Vault private endpoint for secret retrieval.
## Diagram (mermaid)
```mermaid
graph TD
    subgraph "Internet"
        U[Users]
    end
    U -->|HTTPS| AG[Azure Application Gateway + WAF]
    AG -->|Private Link| PD[Private DNS Zone]
    PD -->|VIP| LB[Internal Load Balancer]
    LB -->|HTTPS| ACA[Azure Container Apps]
    LB -->|TCP| AKS[AKS Cluster]
    AKS -->|mTLS| DB[(MySQL/PostgreSQL)] 
    AKS -->|Private Endpoint| KV[Key Vault]
    ACA -->|VNet Integration| subnet-apps
    AKS -->|VNet Integration| subnet-control
    DB -.->|Audit| AUD[Azure Monitor Log Analytics]
```