# Architecture diagram

Dependencies always point inward: outer layers know inner layers, never the reverse.

```mermaid
flowchart TD
    I["infrastructure<br/>CLI, config, composition root"] --> A["adapters<br/>SQLite and in-memory repositories, presenters"]
    A --> U["application<br/>use cases, DTOs, repository interfaces"]
    U --> D["domain<br/>entities and business rules"]
    I --> U
    I --> D
    A --> D
```