# Gestão SX — orientações para desenvolvimento

ERP SaaS brasileiro da Zentrix Tech. Idioma pt-BR, BRL, fuso `America/Sao_Paulo`.

- Monólito modular: Django/DRF/PostgreSQL e React/TypeScript/Vite.
- Regras, validações e autorização no backend. Nunca confie em tenant, valor ou permissão enviados pelo cliente.
- Toda entidade de negócio pertence a tenant; consultas e mutações devem aplicar o escopo da associação autenticada.
- Dinheiro usa `Decimal`/`DecimalField`; nunca `float`.
- Operações relevantes são auditáveis. Não exclua silenciosamente registros financeiros confirmados.
- Segredos via ambiente, `.env` fora do Git. APIs privadas negam acesso por padrão.
- Use serviços de domínio para fluxos transacionais, migrações para schema e dados fictícios somente em desenvolvimento/demonstração.
- Frontend acessível, responsivo, tipado, com estados de carregamento, erro e vazio.
- Backend: pytest, Ruff, `manage.py check`; frontend: build e testes relevantes.
- Não declarar produção pronta sem revisão de segurança, backups restaurados e implantação validada.

Consulte `documentation/ROADMAP.md`, `ARCHITECTURE.md` e `PROGRESS.md` para escopo e decisões atuais.
