#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 682 (PIL, offline).

Desenha a bancada de eletrônica: madeira, placa verde com LEDs e o
multímetro amarelo; no GIF, os casos são energizados um a um e o
display sobe até 80.0% (a falha do reembolso acende vermelha).
"""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 1200, 800
MADEIRA = (74, 52, 33)
PLACA = (36, 59, 46)
AMARELO = (242, 183, 5)
CREME = (247, 239, 219)
VERDE = (87, 204, 94)
VERMELHO = (231, 76, 60)

CASOS = [
    ("POST /cobrancas", True), ("GET /cobrancas/{id}", True),
    ("POST /cobrancas/{id}/reembolso", False), ("GET /cobrancas/{id} 404", True),
    ("POST /webhooks/pagamento", True),
]


def fonte(tamanho, negrito=False, mono=False):
    nomes = []
    if mono:
        nomes.append("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
    nomes.append("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if negrito
                 else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
    for c in nomes:
        if os.path.exists(c):
            return ImageFont.truetype(c, tamanho)
    return ImageFont.load_default()


def desenhar(energizados=5, legenda=""):
    img = Image.new("RGB", (W, H), MADEIRA)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 120):
        d.line([x, 0, x, H], fill=(66, 48, 30), width=3)
    d.text((48, 34), "ARA 682 · Testador de Integrações", font=fonte(40, True), fill=CREME)
    d.text((48, 88), "integrações validadas antes de quebrar em produção",
           font=fonte(23), fill=(216, 201, 168))
    # placa verde com LEDs
    d.rounded_rectangle([48, 150, 700, 640], 18, fill=PLACA, outline=(87, 204, 94), width=2)
    d.text((84, 182), "placa de testes — gateway fictício", font=fonte(26, True), fill=CREME)
    for i, (nome, passou) in enumerate(CASOS):
        y = 252 + i * 72
        if i < energizados:
            cor = VERDE if passou else VERMELHO
        else:
            cor = (90, 110, 96)
        d.ellipse([92, y, 122, y + 30], fill=cor)
        d.text((142, y), nome, font=fonte(24, mono=True), fill=(232, 242, 228))
        if i < energizados:
            d.text((142, y + 34), "✓ passa" if passou else "✗ valor_centavos veio como texto",
                   font=fonte(20), fill=VERDE if passou else (255, 160, 140))
    # multímetro
    d.rounded_rectangle([760, 150, 1130, 640], 42, fill=AMARELO, outline=(28, 28, 28), width=5)
    passaram = sum(1 for _, p in CASOS[:energizados] if p)
    taxa = 100 * passaram / energizados if energizados else 0
    d.rounded_rectangle([800, 196, 1090, 316], 12, fill=(32, 38, 31))
    d.text((945, 222), f"{taxa:.1f}%", font=fonte(64, mono=True),
           fill=(159, 232, 112) if taxa == 100 or not energizados else (255, 209, 102),
           anchor="ma")
    d.text((945, 292), "APROVAÇÃO", font=fonte(19, mono=True), fill=(159, 232, 112), anchor="ma")
    d.ellipse([862, 356, 1028, 522], fill=CREME, outline=(43, 43, 43), width=16)
    d.line([945, 439, 1006, 392], fill=(192, 57, 43), width=9)
    d.ellipse([846, 556, 890, 600], fill=(192, 57, 43), outline=(28, 28, 28), width=4)
    d.ellipse([1000, 556, 1044, 600], fill=(43, 43, 43), outline=(28, 28, 28), width=4)
    d.line([868, 600, 700, 660], fill=(192, 57, 43), width=7)
    d.line([1022, 600, 700, 690], fill=(28, 28, 28), width=7)
    if legenda:
        d.rectangle([0, H - 60, W, H], fill=(40, 28, 17))
        d.text((48, H - 46), legenda, font=fonte(24, True), fill=(255, 209, 102))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    desenhar(legenda="4 de 5 passam — o reembolso quebrou o contrato, e a bancada pegou").save(
        os.path.join(RAIZ, "assets", "print.png"))
    quadros = [desenhar(energizados=0, legenda="bancada pronta: respostas gravadas, zero rede")]
    for i in range(1, 6):
        quadros.append(desenhar(energizados=i, legenda=f"energizando caso {i} de 5…"))
    quadros.append(desenhar(legenda="80.0% — falha achada antes da produção"))
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=1050, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
