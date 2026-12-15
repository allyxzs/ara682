"""Página da bancada de eletrônica: madeira escura, placa verde,
multímetro amarelo com display LCD, fios vermelho/preto e LEDs."""
import html
import json

from .core import executar_suite
from .demo import suite_demo


def pagina_html():
    suite = suite_demo()
    relatorio = executar_suite(suite)
    leds = "\n".join(
        f'<li class="{"ok" if r["passou"] else "falha"}">'
        f'<span class="led"></span>{html.escape(r["metodo"])} '
        f'{html.escape(r["caminho"])} — {html.escape(r["nome"])}</li>'
        for r in relatorio["resultados"])
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 682 · Testador de Integrações</title>
<style>
 body{{margin:0;background:repeating-linear-gradient(90deg,#4a3421 0 90px,#42301e 90px 180px);
  font-family:Georgia,'Times New Roman',serif;color:#e8f2e4}}
 header{{padding:24px 32px 4px}} h1{{margin:0;font-size:31px;color:#f7efdb}}
 .slogan{{font-style:italic;color:#d8c9a8;margin:4px 0 0}}
 main{{display:grid;grid-template-columns:340px 1fr;gap:22px;padding:18px 32px 34px;align-items:start}}
 @media(max-width:900px){{main{{grid-template-columns:1fr}}}}
 .multimetro{{background:#f2b705;border:4px solid #1c1c1c;border-radius:38px;padding:26px;
  color:#1c1c1c;box-shadow:0 16px 40px #000a;text-align:center}}
 .lcd{{background:#20261f;border-radius:12px;padding:16px 10px;color:#9fe870;
  font-family:ui-monospace,monospace}}
 .lcd .taxa{{font-size:58px;line-height:1}}
 .lcd .rotulo{{font-size:14px;letter-spacing:2px}}
 .disco{{width:150px;height:150px;border-radius:50%;background:#f7efdb;border:14px solid #2b2b2b;
  margin:22px auto 6px;position:relative}}
 .ponteiro{{position:absolute;left:50%;top:50%;width:64px;height:7px;background:#c0392b;
  border-radius:4px;transform-origin:0 50%;transform:rotate(-38deg)}}
 .bornes{{display:flex;justify-content:center;gap:44px;margin-top:16px}}
 .borne{{width:30px;height:30px;border-radius:50%;border:4px solid #1c1c1c}}
 .vermelho{{background:#c0392b}} .preto{{background:#2b2b2b}}
 .placa{{background:#243b2e;border:2px solid #57cc5e55;border-radius:16px;padding:20px 24px;
  box-shadow:inset 0 0 50px #0008}}
 .placa h2{{margin:0 0 10px;color:#f7efdb}}
 ul.leds{{list-style:none;padding:0;margin:0 0 16px;line-height:2}}
 .led{{display:inline-block;width:13px;height:13px;border-radius:50%;margin-right:10px;
  vertical-align:middle}}
 li.ok .led{{background:#57cc5e;box-shadow:0 0 10px #57cc5e}}
 li.falha .led{{background:#e74c3c;box-shadow:0 0 10px #e74c3c}}
 button{{background:#f2b705;border:0;border-radius:9px;padding:10px 16px;font-family:inherit;
  font-weight:bold;cursor:pointer;color:#1c1c1c}} button:hover{{background:#ffc61a}}
 textarea{{width:100%;box-sizing:border-box;background:#16241b;color:#e8f2e4;
  border:1px solid #57cc5e55;border-radius:10px;padding:10px;
  font-family:ui-monospace,monospace;font-size:12px}}
 pre{{white-space:pre-wrap;font-size:13px;line-height:1.55;color:#d9ecd2}}
 .fio{{height:6px;border-radius:3px;margin:8px 0}}
</style></head><body>
<header><h1>ARA 682 · Testador de Integrações</h1>
<p class="slogan">Integrações validadas antes de quebrar em produção — na bancada, com a resposta gravada.</p></header>
<main>
 <section class="multimetro" aria-label="Multímetro com a taxa de aprovação">
  <div class="lcd"><div class="taxa" id="taxa">{relatorio['taxa_aprovacao']:.1f}%</div>
  <div class="rotulo">APROVAÇÃO DA SUÍTE</div></div>
  <div class="disco"><div class="ponteiro"></div></div>
  <p><strong>{relatorio['passaram']}/{relatorio['total']} casos</strong> ·
     {len(relatorio['endpoints_cobertos'])} endpoints cobertos</p>
  <div class="bornes"><div class="borne vermelho"></div><div class="borne preto"></div></div>
  <div class="fio" style="background:#c0392b"></div>
  <div class="fio" style="background:#1c1c1c"></div>
 </section>
 <section class="placa">
  <h2>Placa de testes (demo)</h2>
  <ul class="leds">{leds}</ul>
  <p><button id="btn-testar" type="button">Energizar: rodar a suíte abaixo</button></p>
  <textarea id="json" rows="12" aria-label="Suíte em JSON">{html.escape(json.dumps(suite, ensure_ascii=False))}</textarea>
  <pre id="saida" aria-live="polite"></pre>
 </section>
</main>
<script>
document.getElementById('btn-testar').addEventListener('click', async () => {{
  const saida = document.getElementById('saida');
  try {{
    const r = await fetch('/api/testar', {{method:'POST',
      headers:{{'Content-Type':'application/json'}},
      body: document.getElementById('json').value}});
    const j = await r.json();
    if (r.ok) {{
      document.getElementById('taxa').textContent = j.relatorio.taxa_aprovacao.toFixed(1) + '%';
      saida.textContent = j.resumo;
    }} else saida.textContent = 'Erro: ' + (j.erro || r.status);
  }} catch (e) {{ saida.textContent = 'Erro: ' + e.message; }}
}});
</script></body></html>"""
