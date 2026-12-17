# TrustBreaker AI – Project Structure

```text
TrustBreaker-AI/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── models/
│   │   ├── verifiers/
│   │   └── utils/
│   │
│   ├── tests/
│   ├── config.py
│   ├── requirements.txt
│   └── run.py
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/
│       ├── hooks/
│       └── assets/
│
├── benchmarks/
│   ├── maths/
│   ├── reasoning/
│   └── schemas/
│
├── docs/
│   ├── architecture.md
│   ├── database-schema.md
│   ├── api-contracts.md
│   └── project-structure.md
│
├── .env.example
├── .gitignore
└── README.md
```

## Folder Responsibilities

### backend/
Contains Flask APIs, model integrations, database operations and verification logic.

### frontend/
Contains the React user interface, dashboard and API communication.

### benchmarks/
Contains benchmark questions, answer keys and benchmark schemas.

### docs/
Contains project documentation and technical design decisions.

## Important Rules

- Keep API routes separate from business logic.
- Keep model integrations inside services.
- Keep verification logic inside verifiers.
- Never commit API keys or secrets.
- Add tests for important backend functionality.
