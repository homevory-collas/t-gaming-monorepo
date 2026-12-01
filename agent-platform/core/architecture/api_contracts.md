# API Contracts (OpenAPI 3.1)

> **Overview** – Contract‑first definitions for the core services that compose the agent‑platform. All specs are stored under `core/contracts/` and served via a central API‑gateway that enforces authentication and rate‑limiting.

---
## 1. Common Security Scheme
```yaml
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT   # opaque JWT issued by Auth Service (OAuth2 Resource Server)
    apiKey:
      type: apiKey
      in: header
      name: X-API-Key   # optional for internal service‑to‑service calls
```
All service paths reference `security: [bearerAuth]` where appropriate.

---
## 2. Token Factory Service
**Path:** `/token-factory/openapi.yaml`
| Tag | Description |
|-----|-------------|
|-----|-------------|
| `createToken` | Mint a new ERC‑20/721/1155 token for a project. |
| `updateTokenMetadata` | Adjust symbol, decimals, URI. |
| `transferToken` | Move tokens between wallets. |
| `getTokenBalance` | Query on‑chain or cached balance. |

### Sample operation: `createToken`
```yaml
paths:
  /v1/tokens:
    post:
      summary: Create a new token under a project
      operationId: createToken
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateTokenRequest'
      responses:
        '201':
          description: Token created
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/TokenResponse'
        '400':
          description: Validation error
        '403':
          description: Insufficient permissions

components:
  schemas:
    CreateTokenRequest:
      type: object
      required: [projectId, symbol, decimals, network, contractType]
      properties:
        projectId:
          type: string
          format: uuid
        symbol:
          type: string
          minLength: 1
          maxLength: 16
        decimals:
          type: integer
          minimum: 0
          maximum: 18
        network:
          type: string
          enum: [ETH, BSC, SOL, POL]
        contractType:
          type: string
          enum: [ERC20, ERC721, ERC1155]
    TokenResponse:
      type: object
      properties:
        id:
          type: string
          format: uuid
        symbol:
          type: string
        contractAddress:
          type: string
        network:
          type: string
        createdAt:
          type: string
          format: date-time
```

---
## 3. Board Service (Matchmaking / Leaderboard)
**Path:** `/board/openapi.yaml`
| Tag | Description |
|-----|-------------|
|-----|-------------|
| `createMatch` | Start a new game match. |
| `submitScore` | Upload player score. |
| `getLeaderboard` | Retrieve top players per game mode. |

### Sample operation: `submitScore`
```yaml
paths:
  /v1/score:
    post:
      summary: Submit a game score
      operationId: submitScore
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/ScoreSubmission'
      responses:
        '202':
          description: Score accepted for processing
        '400':
          description: Invalid payload

components:
  schemas:
    ScoreSubmission:
      type: object
      required: [agentId, matchId, score]
      properties:
        agentId:
          type: string
          format: uuid
        matchId:
          type: string
          format: uuid
        score:
          type: integer
          minimum: 0
```

---
## 4. Wallet Service
**Path:** `/wallet/openapi.yaml`
| Tag | Description |
|-----|-------------|
|-----|-------------|
| `createWallet` | Provision a deterministic wallet for an agent. |
| `getWalletInfo` | Retrieve address, balance, network. |
| `signTransaction` | Sign a raw transaction (offline sign‑only). |

### Sample operation: `createWallet`
```yaml
paths:
  /v1/wallets:
    post:
      summary: Provision a new wallet
      operationId: createWallet
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateWalletRequest'
      responses:
        '201':
          description: Wallet address returned
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/WalletResponse'
        '409':
          description: Wallet already exists for agent/network

components:
  schemas:
    CreateWalletRequest:
      type: object
      required: [agentId, network]
      properties:
        agentId:
          type: string
          format: uuid
        network:
          type: string
          enum: [ETH, BSC, SOL, POL]
    WalletResponse:
      type: object
      properties:
        id:
          type: string
          format: uuid
        address:
          type: string
        network:
          type: string
        createdAt:
          type: string
          format: date-time
```

---
## 5. Agent Registry Service
**Path:** `/agent-registry/openapi.yaml`
| Tag | Description |
|-----|-------------|
|-----|-------------|
| `registerAgent` | Register a new agent instance (metadata, capabilities). |
| `updateAgentStatus` | Change agent health/status. |
| `getAgentCapabilities` | List supported features (token‑factory, board, etc.). |

### Sample operation: `registerAgent`
```yaml
paths:
  /v1/agents:
    post:
      summary: Register a new agent
      operationId: registerAgent
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/AgentRegistration'
      responses:
        '201':
          description: Agent registered
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AgentResponse'
        '400':
          description: Duplicate agent ID or missing caps

components:
  schemas:
    AgentRegistration:
      type: object
      required: [agentId, capabilities]
      properties:
        agentId:
          type: string
          format: uuid
        name:
          type: string
          maxLength: 64
        capabilities:
          type: array
          items:
            type: string
            enum: [TOKEN_FACTORY, BOARD, WALLET, GOVERNANCE]
        ttl:
          type: integer
          description: TTL (seconds) for the registration; 0 = permanent
    AgentResponse:
      type: object
      properties:
        agentId:
          type: string
          format: uuid
        name:
          type: string
        status:
          type: string
          enum: [ACTIVE, INACTIVE, DRAFT]
        registeredAt:
          type: string
          format: date-time
```

---
**Note:** All four OpenAPI files live in `core/contracts/` and are version‑controlled. The API‑gateway generates clients (TypeScript, Python) and enforces the security schemes above.
