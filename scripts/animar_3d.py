"""Anima o gráfico 3D gerado pelo github-profile-3d-contrib.

Uma onda de luz vermelha atravessa o calendário em loop, da esquerda para a direita.
Os dias com contribuição brilham mais forte quando a onda passa.
Roda logo depois da action, no workflow .github/workflows/contribuicoes-3d.yml:
    python3 scripts/animar_3d.py profile-3d-contrib/profile-vermelho.svg
"""

import re
import sys
from pathlib import Path

CICLO = 7.0      # segundos entre uma onda e a próxima
TRAVESSIA = 3.2  # quanto tempo a onda leva para cruzar o gráfico
LARGURA = 1280
NEON = (255, 59, 59)
MARCA = "/* onda-vermelha */"


def rgb(texto: str) -> tuple:
    texto = texto.strip()
    if texto.startswith("#"):
        h = texto[1:]
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(n) for n in re.findall(r"\d+", texto)[:3])


def misturar(a: tuple, b: tuple, t: float) -> str:
    return "rgb({}, {}, {})".format(*(round(x + (y - x) * t) for x, y in zip(a, b)))


def cores_do_topo(css: str) -> dict:
    return {int(n): rgb(c) for n, c in re.findall(r"\.cont-top-(\d)\s*\{\s*fill:\s*([^;]+);", css)}


def keyframes(cores: dict, forca_vazio: float, forca_cheio: float) -> str:
    blocos = []
    for nivel, cor in sorted(cores.items()):
        forca = forca_vazio if nivel == 0 else forca_cheio
        base, pico = misturar(cor, cor, 0), misturar(cor, NEON, forca)
        blocos.append(
            f"@keyframes onda-{nivel} {{ 0%, 16%, 100% {{ fill: {base}; }} 6% {{ fill: {pico}; }} }}"
        )
    return "\n".join(blocos)


def animar(svg: str) -> str:
    if MARCA in svg:
        return svg
    inicio_dark = svg.find("@media (prefers-color-scheme: dark)")
    claro = cores_do_topo(svg[:inicio_dark] if inicio_dark != -1 else svg)
    escuro = cores_do_topo(svg[inicio_dark:]) if inicio_dark != -1 else {}

    css = [MARCA]
    css += [f".cont-top-{n} {{ animation: onda-{n} {CICLO}s ease-in-out infinite; }}" for n in claro]
    css.append(keyframes(claro, 0.35, 0.55))
    if escuro:
        css.append("@media (prefers-color-scheme: dark) {\n" + keyframes(escuro, 0.45, 0.6) + "\n}")
    css.append("@media (prefers-reduced-motion: reduce) { [class^=cont-top] { animation: none; } }")
    svg = svg.replace("</style>", "\n".join(css) + "\n</style>", 1)

    # cada coluna começa a brilhar um pouco depois da anterior, o que forma a onda
    def atrasar(m: re.Match) -> str:
        x = float(m.group(2))
        atraso = max(0.0, x / LARGURA) * TRAVESSIA
        return f'{m.group(1)}<rect style="animation-delay: {atraso:.2f}s" '

    return re.sub(
        r'(<g transform="translate\(([-\d.]+) [-\d.]+\)">(?:<animateTransform[^>]*>(?:</animateTransform>)?)?)<rect (?=[^>]*class="cont-top-)',
        atrasar, svg,
    )


def main() -> None:
    arquivo = Path(sys.argv[1] if len(sys.argv) > 1 else "profile-3d-contrib/profile-vermelho.svg")
    arquivo.write_text(animar(arquivo.read_text(encoding="utf-8")), encoding="utf-8")
    print("onda adicionada em", arquivo)


if __name__ == "__main__":
    main()
