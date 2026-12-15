"""CLI do ARA 682."""
import json
import sys

from . import __version__
from .core import executar_suite, grafico_svg, resumo_texto, validar_suite
from .demo import suite_demo, texto_demo
from .server import PORTA, servir

USO = f"""ARA 682 · Testador de Integrações — integrações validadas antes de quebrar em produção

Uso:
  ara682 demo                      suíte fictícia (offline, determinística)
  ara682 testar <suite.json>       roda os casos contra as respostas gravadas
  ara682 grafico [saida.svg]       multímetro em SVG com a taxa da demo
  ara682 serve                     UI em http://127.0.0.1:{PORTA}
  ara682 --version"""


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("help", "--help", "-h"):
        print(USO)
        return 0
    comando = args[0]
    if comando == "demo":
        sys.stdout.write(texto_demo())
        return 0
    if comando == "testar":
        if len(args) < 2:
            print("uso: ara682 testar <suite.json>", file=sys.stderr)
            return 2
        try:
            with open(args[1], encoding="utf-8") as f:
                suite = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(f"erro: {e}", file=sys.stderr)
            return 1
        erros = validar_suite(suite)
        if erros:
            print("erro: " + "; ".join(erros), file=sys.stderr)
            return 1
        relatorio = executar_suite(suite)
        sys.stdout.write(resumo_texto(relatorio))
        return 0 if relatorio["falharam"] == 0 else 1
    if comando == "grafico":
        saida = args[1] if len(args) > 1 else "assets/grafico.svg"
        with open(saida, "w", encoding="utf-8") as f:
            f.write(grafico_svg(executar_suite(suite_demo())))
        print(f"gráfico escrito em {saida}")
        return 0
    if comando == "serve":
        servir()
        return 0
    if comando in ("--version", "versao", "-v"):
        print(f"ara682 {__version__}")
        return 0
    print(f"comando desconhecido: {comando}", file=sys.stderr)
    print(USO, file=sys.stderr)
    return 2
