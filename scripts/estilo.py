"""Cores, fontes e utilidades dos desenhos do perfil: a mesma identidade de https://thiagobrito.is-a.dev"""
import base64
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
CREME, VINHO, PRETO, APOIO = "#f0e3d3", "#560001", "#0b0909", "#5f5148"
FIO = "rgba(11,9,9,.22)"


def embutir(caminho: str) -> str:
    """Numa imagem do README nada pode vir de fora: fontes e fotos vão dentro do SVG."""
    return base64.b64encode((ASSETS / caminho).read_bytes()).decode()


def fontes(*nomes: str) -> str:
    """Anton (.a) nos títulos e Newsreader (.n) no texto."""
    arquivos = {"Anton": ("anton", "400"), "Newsreader": ("newsreader", "400 650")}
    regras = []
    for nome in nomes:
        arquivo, peso = arquivos[nome]
        regras.append(f"@font-face{{font-family:{nome};font-weight:{peso};src:url(data:font/woff2;base64,{embutir(f'fontes/{arquivo}.woff2')}) format('woff2')}}")
    return "".join(regras) + ".a{font-family:Anton,Impact,sans-serif;font-kerning:none}.n{font-family:Newsreader,Georgia,serif}"


PARADO = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def salvar(nome: str, largura: int, altura: int, titulo: str, estilo: str, corpo: str) -> None:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" width="{largura}" height="{altura}" role="img">'
        f"<title>{titulo}</title><style>{estilo}{PARADO}</style>{corpo}</svg>\n"
    )
    (ASSETS / nome).write_text(svg, encoding="utf-8")
    print(nome, f"{len(svg) / 1024:.0f} KB")
