"""Suíte fictícia fixa (referência 2026-12-15): integração com um
gateway de pagamentos imaginário, respostas gravadas à mão — incluindo
uma falha de contrato de propósito, para o relatório ter o que mostrar.
"""
from .core import executar_suite, resumo_texto


def suite_demo():
    return {
        "nome": "Gateway de pagamentos fictício (demo, 2026-12-15)",
        "casos": [
            {
                "nome": "criar cobrança aprovada",
                "metodo": "POST", "caminho": "/cobrancas",
                "requisicao": {"valor_centavos": 5890, "token": "tok_demo_9f27c1ab"},
                "resposta_gravada": {
                    "status": 201,
                    "cabecalhos": {"Content-Type": "application/json"},
                    "corpo": {"id": "cob_1042", "status": "aprovada",
                              "valor_centavos": 5890, "taxa_centavos": 174},
                },
                "esperado": {
                    "status": 201,
                    "esquema": {"id": "string", "status": "string",
                                "valor_centavos": "integer"},
                    "contem": {"status": "aprovada"},
                    "cabecalhos": {"content-type": "json"},
                },
                "linha_de_base": {"id": "cob_0999", "status": "aprovada",
                                  "valor_centavos": 1000, "taxa_centavos": 30},
            },
            {
                "nome": "consultar cobrança",
                "metodo": "GET", "caminho": "/cobrancas/{id}",
                "requisicao": {"id": "cob_1042"},
                "resposta_gravada": {
                    "status": 200,
                    "cabecalhos": {"Content-Type": "application/json"},
                    "corpo": {"id": "cob_1042", "status": "aprovada",
                              "cliente": {"nome": "Loja Exemplo", "documento": "12.345.678/0001-90"}},
                },
                "esperado": {
                    "status": 200,
                    "esquema": {"id": "string", "cliente.nome": "string"},
                    "contem": {"cliente.nome": "Loja Exemplo"},
                },
            },
            {
                "nome": "reembolso devolve valor como texto (quebra de contrato)",
                "metodo": "POST", "caminho": "/cobrancas/{id}/reembolso",
                "requisicao": {"id": "cob_1042", "senha_api": "segredo-demo-4711"},
                "resposta_gravada": {
                    "status": 200,
                    "cabecalhos": {"Content-Type": "application/json"},
                    "corpo": {"id": "cob_1042", "status": "reembolsada",
                              "valor_centavos": "5890"},
                },
                "esperado": {
                    "status": 200,
                    "esquema": {"status": "string", "valor_centavos": "integer"},
                    "contem": {"status": "reembolsada"},
                },
                "linha_de_base": {"id": "cob_0999", "status": "reembolsada",
                                  "valor_centavos": 1000},
                "regressao_estrita": True,
            },
            {
                "nome": "cobrança inexistente dá 404",
                "metodo": "GET", "caminho": "/cobrancas/{id}",
                "requisicao": {"id": "cob_0000"},
                "resposta_gravada": {
                    "status": 404,
                    "cabecalhos": {"Content-Type": "application/json"},
                    "corpo": {"erro": "cobrança não encontrada"},
                },
                "esperado": {"status": 404, "esquema": {"erro": "string"}},
            },
            {
                "nome": "webhook de confirmação",
                "metodo": "POST", "caminho": "/webhooks/pagamento",
                "requisicao": {"evento": "pagamento.confirmado"},
                "resposta_gravada": {
                    "status": 200,
                    "cabecalhos": {"Content-Type": "application/json"},
                    "corpo": {"recebido": True, "eventos": [{"tipo": "pagamento.confirmado"}]},
                },
                "esperado": {
                    "status": 200,
                    "esquema": {"recebido": "boolean", "eventos.0.tipo": "string"},
                    "contem": {"eventos.0.tipo": "pagamento.confirmado"},
                },
            },
        ],
    }


def texto_demo():
    relatorio = executar_suite(suite_demo())
    return resumo_texto(relatorio) + (
        "\nLeitura: 4 de 5 passam. O reembolso quebrou o contrato — "
        "valor_centavos\nvoltou como texto (\"5890\") em vez de inteiro, "
        "e a regressão estrita pegou.\nÉ exatamente a quebra que este "
        "agente existe para achar antes da produção.\n"
    )
