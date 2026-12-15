import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from testador_integracoes.core import (
    buscar_caminho, diferencas_regressao, executar_caso, executar_suite,
    grafico_svg, mascarar, resumo_texto, validar_suite,
)
from testador_integracoes.demo import suite_demo, texto_demo
from testador_integracoes.server import Manipulador


class TestNucleo(unittest.TestCase):
    def test_demo_quatro_de_cinco(self):
        rel = executar_suite(suite_demo())
        self.assertEqual((rel["total"], rel["passaram"], rel["falharam"]), (5, 4, 1))
        self.assertEqual(rel["taxa_aprovacao"], 80.0)
        falha = [r for r in rel["resultados"] if not r["passou"]][0]
        self.assertTrue(any("valor_centavos" in f for f in falha["falhas"]))

    def test_validacao(self):
        self.assertEqual(validar_suite(suite_demo()), [])
        self.assertTrue(validar_suite({"casos": []}))
        ruim = {"casos": [{"nome": "x", "metodo": "GET", "caminho": "sem-barra",
                           "resposta_gravada": {"status": "200"},
                           "esperado": {"esquema": {"a": "planeta"}}}]}
        self.assertGreaterEqual(len(validar_suite(ruim)), 3)

    def test_contrato_esquema_e_cabecalho(self):
        caso = {"nome": "t", "metodo": "GET", "caminho": "/x",
                "resposta_gravada": {"status": 200, "cabecalhos": {"X-Tipo": "json"},
                                     "corpo": {"a": {"b": [1, 2]}, "n": 3}},
                "esperado": {"status": 201, "esquema": {"a.b.0": "integer", "n": "string"},
                             "contem": {"n": 4}, "cabecalhos": {"x-tipo": "xml"}}}
        r = executar_caso(caso)
        self.assertFalse(r["passou"])
        self.assertEqual(len(r["falhas"]), 4)

    def test_regressao(self):
        diffs = diferencas_regressao({"a": 1, "b": {"c": "x"}},
                                     {"a": "1", "b": {}, "d": True})
        self.assertTrue(any("a:" in d for d in diffs))
        self.assertTrue(any("b.c" in d and "sumiu" in d for d in diffs))
        self.assertTrue(any("d:" in d and "novo" in d for d in diffs))
        self.assertEqual(diferencas_regressao({"a": 1}, {"a": 2}), [])

    def test_mascarar_segredos(self):
        m = mascarar({"token": "tok_demo_9f27c1ab", "valor": 10,
                      "aninhado": {"senha_api": "segredo-4711"}})
        self.assertTrue(m["token"].startswith("••••"))
        self.assertNotIn("9f27", m["token"])
        self.assertEqual(m["valor"], 10)
        rel = executar_suite(suite_demo())
        self.assertNotIn("segredo-demo", json.dumps(rel))

    def test_caminho_e_determinismo(self):
        self.assertEqual(buscar_caminho({"a": [{"b": 7}]}, "a.0.b"), (True, 7))
        self.assertEqual(buscar_caminho({}, "a.b"), (False, None))
        self.assertEqual(texto_demo(), texto_demo())
        rel = executar_suite(suite_demo())
        self.assertEqual(grafico_svg(rel), grafico_svg(rel))
        self.assertIn("80.0%", grafico_svg(rel))
        self.assertIn("PASSA", resumo_texto(rel))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.base = f"http://127.0.0.1:{cls.servidor.server_address[1]}"
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def test_health_demo_pagina(self):
        with urllib.request.urlopen(self.base + "/api/health") as r:
            self.assertEqual(json.load(r), {"ok": True, "agente": "ara682", "porta": 6820})
        with urllib.request.urlopen(self.base + "/api/demo") as r:
            self.assertEqual(json.load(r)["relatorio"]["passaram"], 4)
        with urllib.request.urlopen(self.base + "/") as r:
            pagina = r.read().decode("utf-8")
        self.assertIn("Testador de Integrações", pagina)
        self.assertIn("multimetro", pagina)
        self.assertIn("80.0%", pagina)

    def test_post_testar(self):
        corpo = json.dumps(suite_demo()).encode("utf-8")
        req = urllib.request.Request(self.base + "/api/testar", data=corpo,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            dados = json.load(r)
        self.assertEqual(dados["relatorio"]["falharam"], 1)
        req_ruim = urllib.request.Request(self.base + "/api/testar", data=b"{}",
                                          headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req_ruim)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
