"""Desenha o banner e os botões do README. Só precisa rodar de novo se o desenho mudar.

Uso: python3 scripts/banner.py
"""
from estilo import APOIO, CREME, PRETO, VINHO, embutir, fontes, salvar

L, A, MARGEM = 1280, 560, 48
# largura de cada letra da Anton, em corpo 1: com ela, as duas linhas do nome ocupam a mesma largura
LETRAS = {"T": 0.396, "H": 0.499, "I": 0.227, "A": 0.485, "G": 0.485, "O": 0.486, "B": 0.479, "R": 0.477}
ALTURA = 0.86  # altura das maiúsculas da Anton, em corpo 1


def palavra(texto: str, largura: float, topo: float, atraso: float) -> tuple[str, float]:
    """Uma linha do nome, com uma letra por vez subindo de trás da linha de base. Devolve também onde ela termina."""
    corpo = largura / sum(LETRAS[c] for c in texto)
    base, x, letras = topo + corpo * ALTURA, MARGEM - corpo * (0.028 if texto[0] == "B" else 0.004), []  # o vão que a letra traz à esquerda
    for i, c in enumerate(texto):
        letras.append(f'<text class="s" style="animation-delay:{atraso + i * .05:.2f}s" x="{x:.1f}" y="{base:.1f}">{c}</text>')
        x += LETRAS[c] * corpo
    recorte = f'<clipPath id="{texto}"><rect y="{topo - 4:.0f}" width="{L}" height="{base - topo + 8:.0f}"/></clipPath>'
    return f'{recorte}<g clip-path="url(#{texto})" font-size="{corpo:.1f}">{"".join(letras)}</g>', base


def banner() -> None:
    largura = 450
    thiago, fim = palavra("THIAGO", largura - 6, MARGEM, .1)
    brito, base = palavra("BRITO", largura, fim + 12, .25)
    foto_l = 376
    foto_a = foto_l * 1030 / 824
    foto_x = L - MARGEM - foto_l
    x, direita = MARGEM + largura + 36, foto_x - 36  # a coluna do meio
    ficha = "".join(
        f'<path d="M{x} {168 + i * 48}H{direita}" stroke="{PRETO}" stroke-width="1.5"/>'
        f'<text x="{x}" y="{199 + i * 48}" fill="{APOIO}">{rotulo}</text><text x="{direita}" y="{199 + i * 48}" text-anchor="end">{valor}</text>'
        for i, (rotulo, valor) in enumerate([("Local", "Brasília, DF"), ("Coord.", "15.7939° S 47.8828° W"), ("Hoje", "CDS Solutions")])
    )
    estilo = fontes("Anton", "Newsreader") + (
        ".s{animation:sobe .85s cubic-bezier(.16,1,.3,1) both}@keyframes sobe{from{transform:translateY(110%)}}"
        ".f{animation:abre 1.1s cubic-bezier(.65,0,.15,1) .1s both}@keyframes abre{from{clip-path:inset(100% 0 0 0)}to{clip-path:inset(0 0 0 0)}}"
        ".c{animation:chega .7s ease-out .7s both}@keyframes chega{from{opacity:0;transform:translateY(12px)}}"
        ".s,.f{transform-box:fill-box}"
    )
    corpo = f"""<rect width="{L}" height="{A}" fill="{CREME}"/>
<g class="a" fill="{VINHO}">{thiago}{brito}</g>
<image class="f" x="{foto_x}" y="{(A - foto_a) / 2:.0f}" width="{foto_l}" height="{foto_a:.0f}" href="data:image/webp;base64,{embutir('retrato.webp')}"/>
<g class="n c" fill="{PRETO}" font-size="19">
<g font-size="27" font-weight="650"><text x="{x}" y="72">Software Developer /</text><text x="{x}" y="104">Digital Creator</text></g>
{ficha}<path d="M{x} 312H{direita}" stroke="{PRETO}" stroke-width="1.5"/>
<text x="{x}" y="{base:.0f}" font-size="24" fill="{VINHO}">thiagobrito.is-a.dev</text><path d="M{x + 214} {base - 3:.0f}l11-11m-9 0h9v9" fill="none" stroke="{VINHO}" stroke-width="2"/>
<g font-size="26"><text x="{MARGEM}" y="468">Desenvolvendo soluções digitais através de tecnologia,</text><text x="{MARGEM}" y="501">criatividade e pensamento estratégico.</text></g></g>"""
    salvar("banner.svg", L, A, "Thiago Brito, desenvolvedor de software em Brasília", estilo, corpo)


def botao(nome: str, texto: str, largura: int, cheio: bool = False) -> None:
    cor, fundo = (CREME, VINHO) if cheio else (PRETO, CREME)
    corpo = (
        f'<rect width="{largura}" height="48" fill="{fundo}"/>'
        f'<text class="a" x="18" y="32" font-size="20" letter-spacing=".4" fill="{cor}">{texto.upper()}</text>'
        f'<path d="M{largura - 31} 29l10-10m-8 0h8v8" fill="none" stroke="{CREME if cheio else VINHO}" stroke-width="2.25"/>'
    )
    salvar(f"{nome}.svg", largura, 48, texto, fontes("Anton"), corpo)


if __name__ == "__main__":
    banner()
    botao("botao-portfolio", "Portfólio", 152, cheio=True)
    botao("botao-curriculo", "Currículo", 154)
    botao("botao-linkedin", "LinkedIn", 138)
    botao("botao-email", "E-mail", 118)
