"""Núcleo do ARA 682: casos de teste contra respostas gravadas/simuladas.

Nada aqui acessa a rede: o usuário grava (ou simula) a resposta da
integração e o agente confere contrato, esquema e regressão contra a
linha de base, com relatório passa/falha e segredos mascarados.
"""
import copy
import re

TIPOS = {"string", "number", "integer", "boolean", "object", "array", "null"}
CHAVES_SEGREDO = ("token", "senha", "password", "secret", "chave", "api_key",
                  "authorization", "credencial")


def mascarar(valor):
    """Mascara segredos em qualquer estrutura (dict/lista/texto)."""
    if isinstance(valor, dict):
        return {k: ("••••" + str(v)[-4:] if any(s in k.lower() for s in CHAVES_SEGREDO)
                    and isinstance(v, (str, int)) and str(v) else mascarar(v))
                for k, v in valor.items()}
    if isinstance(valor, list):
        return [mascarar(v) for v in valor]
    return valor


def tipo_de(valor):
    if valor is None:
        return "null"
    if isinstance(valor, bool):
        return "boolean"
    if isinstance(valor, int):
        return "integer"
    if isinstance(valor, float):
        return "number"
    if isinstance(valor, str):
        return "string"
    if isinstance(valor, dict):
        return "object"
    if isinstance(valor, list):
        return "array"
    return type(valor).__name__


def tipo_confere(esperado, valor):
    if esperado == "number":
        return tipo_de(valor) in ("number", "integer")
    return tipo_de(valor) == esperado


def buscar_caminho(corpo, caminho):
    """Busca 'a.b.0.c' num corpo JSON. Devolve (achou, valor)."""
    atual = corpo
    for parte in caminho.split("."):
        if isinstance(atual, dict) and parte in atual:
            atual = atual[parte]
        elif isinstance(atual, list) and parte.isdigit() and int(parte) < len(atual):
            atual = atual[int(parte)]
        else:
            return False, None
    return True, atual


def validar_suite(suite):
    erros = []
    if not isinstance(suite, dict) or not suite.get("casos"):
        return ["suíte sem casos"]
    nomes = set()
    for caso in suite["casos"]:
        nome = caso.get("nome", "?")
        if nome in nomes:
            erros.append(f"caso duplicado: {nome}")
        nomes.add(nome)
        if not caso.get("metodo") or not str(caso.get("caminho", "")).startswith("/"):
            erros.append(f"{nome}: método/caminho inválidos")
        resposta = caso.get("resposta_gravada") or {}
        if not isinstance(resposta.get("status"), int):
            erros.append(f"{nome}: resposta_gravada sem status inteiro")
        esperado = caso.get("esperado") or {}
        for campo, tipo in (esperado.get("esquema") or {}).items():
            if tipo not in TIPOS:
                erros.append(f"{nome}: esquema de {campo} com tipo desconhecido {tipo!r}")
    return erros


def diferencas_regressao(base, atual, prefixo=""):
    """Compara a linha de base com a resposta atual (chaves e tipos)."""
    diffs = []
    if tipo_de(base) != tipo_de(atual) and not (
            tipo_de(base) in ("number", "integer") and tipo_de(atual) in ("number", "integer")):
        return [f"{prefixo or 'raiz'}: tipo mudou de {tipo_de(base)} para {tipo_de(atual)}"]
    if isinstance(base, dict):
        for chave in sorted(base):
            caminho = f"{prefixo}.{chave}" if prefixo else chave
            if chave not in atual:
                diffs.append(f"{caminho}: campo sumiu")
            else:
                diffs += diferencas_regressao(base[chave], atual[chave], caminho)
        for chave in sorted(atual):
            if chave not in base:
                caminho = f"{prefixo}.{chave}" if prefixo else chave
                diffs.append(f"{caminho}: campo novo")
    elif isinstance(base, list) and base and atual:
        diffs += diferencas_regressao(base[0], atual[0], prefixo + ".0")
    return diffs


def executar_caso(caso):
    """Roda um caso contra a resposta gravada. Devolve o veredito."""
    falhas = []
    resposta = caso.get("resposta_gravada") or {}
    esperado = caso.get("esperado") or {}
    corpo = resposta.get("corpo")
    cabecalhos = {k.lower(): v for k, v in (resposta.get("cabecalhos") or {}).items()}

    if "status" in esperado and resposta.get("status") != esperado["status"]:
        falhas.append(f"status: esperado {esperado['status']}, gravado {resposta.get('status')}")
    for campo, tipo in sorted((esperado.get("esquema") or {}).items()):
        achou, valor = buscar_caminho(corpo, campo)
        if not achou:
            falhas.append(f"esquema: campo ausente {campo}")
        elif not tipo_confere(tipo, valor):
            falhas.append(f"esquema: {campo} deveria ser {tipo}, é {tipo_de(valor)}")
    for campo, valor_esperado in sorted((esperado.get("contem") or {}).items()):
        achou, valor = buscar_caminho(corpo, campo)
        if not achou or valor != valor_esperado:
            falhas.append(f"contrato: {campo} esperado {valor_esperado!r}, gravado {valor!r}")
    for nome, trecho in sorted((esperado.get("cabecalhos") or {}).items()):
        if trecho.lower() not in str(cabecalhos.get(nome.lower(), "")).lower():
            falhas.append(f"cabeçalho {nome}: esperado conter {trecho!r}")
    regressao = []
    if "linha_de_base" in caso:
        regressao = diferencas_regressao(caso["linha_de_base"], corpo)
        if caso.get("regressao_estrita"):
            falhas += [f"regressão: {d}" for d in regressao]
    return {
        "nome": caso.get("nome", "?"),
        "metodo": caso.get("metodo", "?"),
        "caminho": caso.get("caminho", "?"),
        "passou": not falhas,
        "falhas": falhas,
        "regressao": regressao,
        "status_gravado": resposta.get("status"),
        "requisicao_mascarada": mascarar(copy.deepcopy(caso.get("requisicao") or {})),
    }


def executar_suite(suite):
    resultados = [executar_caso(c) for c in suite.get("casos", [])]
    passaram = sum(1 for r in resultados if r["passou"])
    endpoints = sorted({f"{r['metodo']} {r['caminho']}" for r in resultados})
    return {
        "nome": suite.get("nome", "suíte sem nome"),
        "total": len(resultados),
        "passaram": passaram,
        "falharam": len(resultados) - passaram,
        "taxa_aprovacao": round(100 * passaram / len(resultados), 1) if resultados else 0.0,
        "endpoints_cobertos": endpoints,
        "resultados": resultados,
    }


def resumo_texto(relatorio):
    linhas = [
        f"Testador de Integrações — {relatorio['nome']}",
        f"Casos: {relatorio['total']} · Passaram: {relatorio['passaram']} · "
        f"Falharam: {relatorio['falharam']} · Aprovação: {relatorio['taxa_aprovacao']:.1f}%",
        f"Endpoints cobertos: {len(relatorio['endpoints_cobertos'])}",
        "",
    ]
    for r in relatorio["resultados"]:
        marca = "✓ PASSA" if r["passou"] else "✗ FALHA"
        linhas.append(f"{marca}  {r['metodo']} {r['caminho']} — {r['nome']} (status gravado {r['status_gravado']})")
        for falha in r["falhas"]:
            linhas.append(f"         · {falha}")
        for diff in r["regressao"]:
            if not any(diff in f for f in r["falhas"]):
                linhas.append(f"         · regressão (aviso): {diff}")
    return "\n".join(linhas) + "\n"


def grafico_svg(relatorio):
    """Multímetro em SVG: display com a taxa e LEDs por caso. Determinístico."""
    W, H = 960, 560
    taxa = relatorio["taxa_aprovacao"]
    cor_display = "#9fe870" if taxa == 100 else "#ffd166" if taxa >= 70 else "#ff8c66"
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="#243b2e"/>',
        '<rect x="300" y="60" width="360" height="440" rx="36" fill="#f2b705" stroke="#1c1c1c" stroke-width="4"/>',
        f'<rect x="340" y="100" width="280" height="110" rx="10" fill="#20261f"/>',
        f'<text x="480" y="168" font-family="monospace" font-size="56" fill="{cor_display}" text-anchor="middle">{taxa:.1f}%</text>',
        '<text x="480" y="198" font-family="monospace" font-size="16" fill="#9fe870" text-anchor="middle">aprovação da suíte</text>',
        f'<text x="480" y="262" font-family="Georgia,serif" font-size="24" fill="#1c1c1c" text-anchor="middle">ARA 682 · Testador</text>',
        f'<text x="480" y="292" font-family="Georgia,serif" font-size="16" fill="#3a3a3a" text-anchor="middle">{relatorio["passaram"]}/{relatorio["total"]} casos · {len(relatorio["endpoints_cobertos"])} endpoints</text>',
        '<circle cx="480" cy="372" r="52" fill="#2b2b2b"/>',
        '<circle cx="480" cy="372" r="40" fill="#f7efdb"/>',
        '<path d="M480 372 L512 342" stroke="#c0392b" stroke-width="6" stroke-linecap="round"/>',
        '<circle cx="400" cy="462" r="14" fill="#c0392b"/><circle cx="480" cy="462" r="14" fill="#2b2b2b"/><circle cx="560" cy="462" r="14" fill="#2b2b2b"/>',
    ]
    for i, r in enumerate(relatorio["resultados"][:10]):
        y = 110 + i * 42
        cor = "#57cc5e" if r["passou"] else "#e74c3c"
        nome = re.sub(r"[<>&]", "", r["nome"])[:34]
        partes.append(f'<circle cx="86" cy="{y}" r="10" fill="{cor}"/>'
                      f'<text x="108" y="{y + 6}" font-family="monospace" font-size="16" fill="#e8f2e4">{nome}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
