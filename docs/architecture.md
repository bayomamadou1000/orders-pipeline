# 🏗️ Architecture

L'API `orders-pipeline` permet de recevoir des commandes clients, d'enregistrer les commandes valides et de produire des journaux au format JSON.

## Schéma d'architecture

```mermaid
flowchart LR
    C(["👤 Clients"])
    A["⚙️ API"]
    S[("🗄️ Stockage")]
    L["📋 Logs JSON"]

    C -->|"POST /orders"| A
    A -->|"Commandes valides"| S
    A -->|"Journaux JSON"| L

    style C fill:#e0e7ff,stroke:#4f46e5,color:#1e1b4b
    style A fill:#dcfce7,stroke:#16a34a,color:#14532d
    style S fill:#fef3c7,stroke:#d97706,color:#78350f
    style L fill:#f3e8ff,stroke:#9333ea,color:#581c87
```

## 🔄 Flux de traitement

```mermaid
flowchart TD
    A(["Client"])
    B["POST /orders"]
    C["API"]
    D[("Stockage")]
    E["Logs JSON"]

    A --> B
    B --> C
    C --> D
    C --> E

    style A fill:#e0e7ff,stroke:#4f46e5,color:#1e1b4b
    style B fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    style C fill:#dcfce7,stroke:#16a34a,color:#14532d
    style D fill:#fef3c7,stroke:#d97706,color:#78350f
    style E fill:#f3e8ff,stroke:#9333ea,color:#581c87
```

---

# 🚀 Exploitation

## 1. Démarrage de l'API

```bash
uvicorn app.main:app --reload
```

## 2. Vérification de la santé

L'endpoint `/health` permet de vérifier l'état de fonctionnement de l'API.

**Requête :**

```http
GET /health
```

**Résultat obtenu :**

```text
INFO: 31.32.199.89:0 - "GET /health HTTP/1.1" 200 OK
```

### Interprétation

| Élément | Résultat |
|---|---|
| Endpoint | `/health` |
| Méthode | GET |
| Code HTTP | 200 OK |
| État | Requête réussie |

## 3. Gestion du pipeline en pause

Lorsque le pipeline est en pause, l'API répond avec le code HTTP `503`.

Le schéma suivant présente le comportement :

```mermaid
flowchart TD
    A["Requête client"]
    B["Vérification du pipeline"]
    C{"Pipeline en pause ?"}
    D["Réponse 503"]
    E["Traitement de la commande"]

    A --> B
    B --> C
    C -->|Oui| D
    C -->|Non| E

    style A fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    style B fill:#e0e7ff,stroke:#4f46e5,color:#1e1b4b
    style C fill:#fef3c7,stroke:#d97706,color:#78350f
    style D fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    style E fill:#dcfce7,stroke:#16a34a,color:#14532d
```

Pour réactiver le pipeline :

```http
POST /admin/pause/false
```