# Modelo de dados — Fase 1

```mermaid
erDiagram
  USER ||--o{ MEMBERSHIP : participates
  TENANT ||--o{ MEMBERSHIP : contains
  USER ||--o{ AUDIT_EVENT : acts
  TENANT ||--o{ AUDIT_EVENT : records
  TENANT { uuid id PK string legal_name string trade_name string tax_id string segment string timezone json settings }
  USER { uuid id PK string email UK string password }
  MEMBERSHIP { uuid id PK uuid tenant_id FK uuid user_id FK string role boolean is_active }
  AUDIT_EVENT { uuid id PK uuid tenant_id FK uuid actor_id FK string action string object_type string object_id datetime created_at }
```

É a fundação, não o esquema completo do ERP. Financeiro e estoque receberão modelos e invariantes transacionais próprios.
