# Padrões de segurança

- Segredos apenas por ambiente/gerenciador; `.env` local ignorado pelo Git.
- DEBUG desabilitado por padrão e hosts explícitos.
- Autorização no backend; membership ativa validada em cada requisição e tarefas.
- Escopo tenant obrigatório em querysets; auditoria sem credenciais ou dados sensíveis desnecessários.
- Anexos futuros exigem limites, validação de conteúdo e armazenamento privado.
- Fluxos financeiros futuros serão transacionais, idempotentes e revertidos por estorno auditado.
- Produção exige TLS, cookies protegidos, CORS restrito, rate limiting, análise de dependências e resposta a incidentes.
- A plataforma apoia privacidade, mas não declara conformidade legal automática.
