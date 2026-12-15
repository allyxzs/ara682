"""Servidor local (só 127.0.0.1:6820), biblioteca padrão."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import executar_suite, resumo_texto, validar_suite
from .demo import suite_demo, texto_demo
from .web import pagina_html

PORTA = 6820


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio na bancada
        pass

    def _json(self, status, valor):
        corpo = json.dumps(valor, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/":
            corpo = pagina_html().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara682", "porta": PORTA})
        elif self.path == "/api/demo":
            relatorio = executar_suite(suite_demo())
            self._json(200, {"suite": suite_demo(), "relatorio": relatorio,
                             "resumo": texto_demo()})
        else:
            self._json(404, {"erro": "rota não encontrada"})

    def do_POST(self):
        if self.path != "/api/testar":
            self._json(404, {"erro": "rota não encontrada"})
            return
        try:
            tamanho = min(int(self.headers.get("Content-Length") or 0), 1_000_000)
            suite = json.loads(self.rfile.read(tamanho) or b"{}")
        except (ValueError, json.JSONDecodeError) as e:
            self._json(400, {"erro": f"JSON inválido: {e}"})
            return
        erros = validar_suite(suite)
        if erros:
            self._json(400, {"erro": "; ".join(erros)})
            return
        relatorio = executar_suite(suite)
        self._json(200, {"relatorio": relatorio, "resumo": resumo_texto(relatorio)})


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 682 no ar em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    servidor.serve_forever()
