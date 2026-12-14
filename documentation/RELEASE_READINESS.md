# Critérios para primeira venda

Este projeto ainda não passou pelos critérios de liberação. O checklist separa um piloto pago, com escopo anunciado limitado, da visão completa de ERP do roadmap.

## Bloqueios para qualquer dado real de cliente

- [ ] Escolher domínio do app e da API no mesmo domínio registrável; aplicar o domínio exato no CORS, CSRF, CSP, links de e-mail e cookies.
- [ ] Ativar hospedagem permitida para uso comercial e aprovar o teto de gasto/cobranças excedentes.
- [ ] Provisionar PostgreSQL de produção separado de Preview; executar todas as migrações e validar o sistema no PostgreSQL real.
- [ ] Configurar SMTP de domínio verificado; testar cadastro, confirmação, reenvio e recuperação no navegador-alvo.
- [ ] Criar política de backup e comprovar uma restauração antes de habilitar escrita de usuários.
- [ ] Configurar firewall/anti-bot e limitação por IP para login, cadastro e envio de e-mail; a limitação atual por conta não substitui proteção de borda.
- [ ] Validar sessão/CSRF/CORS/CSP no domínio final, com testes de isolamento entre tenants e perfis de acesso.
- [ ] Fazer revisão de segurança independente; revisar todos os avisos de `manage.py check --deploy` com segredo real e configuração final.
- [ ] Proteger branch principal do GitHub e exigir CI verde; confirmar que os últimos workflows remotos passaram.

## Bloqueios para aceitar pagamento

- [ ] Definir o produto que será vendido e a lista exata de funções disponíveis no piloto; não anunciar funções do roadmap como existentes.
- [ ] Definir planos, preço, cobrança e cancelamento. O app ainda não cria assinaturas, cobra clientes nem aplica limites de plano.
- [ ] Validar termos, política de privacidade, retenção/exclusão, suporte, faturamento e responsabilidades fiscais com profissionais adequados.
- [ ] Executar piloto com dados fictícios e depois com clientes consentidos, medir erros e validar suporte e processo de recuperação.

## Escopo funcional implementado

Há uma primeira fatia para clientes, produtos, estoque, venda simples e contas a receber. Ainda faltam contas a pagar, fornecedores/compras, estornos financeiros, histórico/relatórios completos, convites e autenticação em dois fatores. Não se deve vender como ERP completo enquanto esses módulos não existirem e forem homologados.

## Evidência local atual

- 17 testes de backend passam com SQLite; PostgreSQL não foi testado.
- Ruff, `manage.py check`, verificação de migrações e build do frontend passam localmente.
- Auditoria local: nenhum alerta conhecido em `pip-audit` e `npm audit`.
- A autenticação por e-mail foi testada com o backend de e-mail local, não com um provedor SMTP real.
- O servidor Vercel, banco, backups restaurados e operação pública ainda não foram validados.
