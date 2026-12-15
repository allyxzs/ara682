# Changelog

## 1.0.0 — 2026-12-15

- Lançamento do ARA 682 — Testador de Integrações (Python, só
  biblioteca padrão), família 6xx de Automação & Integrações.
- Casos de teste locais contra respostas gravadas/simuladas:
  contrato (status, valores esperados, cabeçalhos), esquema (campos
  e tipos, com caminhos pontilhados) e regressão contra linha de
  base (campo que sumiu, campo novo, tipo que mudou; modo estrito
  transforma regressão em falha).
- Relatório passa/falha com taxa de aprovação e endpoints cobertos;
  segredos da requisição (token, senha, chave…) sempre mascarados.
- UI em bancada de eletrônica em `127.0.0.1:6820`: multímetro
  amarelo com display LCD da taxa, placa verde com LEDs por caso,
  fios vermelho/preto e suíte editável. API `/api/health`,
  `/api/demo` e `POST /api/testar`.
- CLI `demo`, `testar` (código de saída 1 se algo falhar — pronto
  para CI), `grafico`, `serve`, `--version`; gráfico SVG do
  multímetro gerado pelo próprio código, determinístico.
- 100% offline: nenhuma integração real é chamada; quem grava a
  resposta é o usuário.
