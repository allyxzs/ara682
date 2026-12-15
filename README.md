# ARA 682 · Testador de Integrações

![Demo do ARA 682](assets/demo.gif)

![Logo](assets/logo.svg)

**Integrações validadas antes de quebrar em produção** — família ARA
6xx de Automação & Integrações. Um agente local e privado, em Python
(só biblioteca padrão), que roda os seus casos de teste contra
respostas **gravadas ou simuladas** da integração: contrato, esquema
e regressão conferidos na bancada, sem chamar serviço nenhum.

## O que faz

- **Casos locais em JSON**: método, caminho, requisição, resposta
  gravada (status, cabeçalhos, corpo) e o esperado.
- **Contrato**: status esperado, valores exatos em caminhos
  pontilhados (`cliente.nome`, `eventos.0.tipo`) e cabeçalhos que
  devem conter um trecho.
- **Esquema**: campos obrigatórios com tipo (`string`, `integer`,
  `number`, `boolean`, `object`, `array`, `null`) — pega o clássico
  “valor voltou como texto”.
- **Regressão contra linha de base**: campo que sumiu, campo novo,
  tipo que mudou; no modo estrito, regressão vira falha.
- **Relatório passa/falha** com taxa de aprovação e endpoints
  cobertos; `testar` sai com código 1 se algo falhar, pronto para CI.
- **Segredos mascarados**: token, senha, chave e afins da requisição
  aparecem como `••••1234` em qualquer saída.

## Exemplo conferido (demo)

`./bin/ara682 demo` energiza a suíte de um gateway de pagamentos
fictício fixo (referência 2026-12-15), com uma quebra de contrato de
propósito:

```text
Testador de Integrações — Gateway de pagamentos fictício (demo, 2026-12-15)
Casos: 5 · Passaram: 4 · Falharam: 1 · Aprovação: 80.0%
Endpoints cobertos: 4

✓ PASSA  POST /cobrancas — criar cobrança aprovada (status gravado 201)
✓ PASSA  GET /cobrancas/{id} — consultar cobrança (status gravado 200)
✗ FALHA  POST /cobrancas/{id}/reembolso — reembolso devolve valor como texto (quebra de contrato) (status gravado 200)
         · esquema: valor_centavos deveria ser integer, é string
         · regressão: valor_centavos: tipo mudou de integer para string
✓ PASSA  GET /cobrancas/{id} — cobrança inexistente dá 404 (status gravado 404)
✓ PASSA  POST /webhooks/pagamento — webhook de confirmação (status gravado 200)
```

## A interface: bancada de eletrônica

![Print da interface](assets/print.png)

Madeira escura, placa verde com um LED por caso (verde passa,
vermelho falha), multímetro amarelo com display LCD mostrando a taxa
de aprovação, disco seletor e fios vermelho/preto. A suíte é
editável e reenergizável na própria página.

![Multímetro gerado](assets/grafico.svg)

## Como rodar

Requer Python 3.10+. Zero dependências.

```bash
./bin/ara682 demo
./bin/ara682 testar exemplo/suite-exemplo.json   # saída 1 se falhar
./bin/ara682 grafico assets/grafico.svg
./bin/ara682 serve                               # UI em http://127.0.0.1:6820
./bin/ara682 --version
```

## API local

Servidor só em `127.0.0.1:6820`:

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara682","porta":6820}` |
| `GET /api/demo` | suíte da demo + relatório + resumo |
| `POST /api/testar` | recebe a suíte em JSON, devolve relatório + resumo (400 se inválida) |

## Testes

```bash
make check   # unittest + grafico byte a byte + demo + exemplo
```

Cobrem contrato/esquema/cabeçalhos, regressão, mascaramento,
determinismo e o servidor (health, demo, POST e página).

## Privacidade

Local e privado: sem rede externa, sem CDN, sem telemetria. Nenhuma
integração real é chamada — quem grava as respostas é você, e os
segredos das requisições nunca aparecem inteiros.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja `LICENSE`.
