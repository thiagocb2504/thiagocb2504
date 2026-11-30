"""Gera assets/terminal.svg: um terminal que digita quem eu sou e mostra meus commits mais recentes.

Roda no GitHub Actions a cada 6 horas (.github/workflows/terminal.yml), mas também funciona local:
    GITHUB_TOKEN=... python3 scripts/terminal.py
Sem token, usa a API pública (limite menor de requisições).
"""

import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USUARIO = "thiagocb2504"
IGNORAR = {USUARIO}  # o repositório do perfil só tem commits de README e de automação
SAIDA = Path(__file__).resolve().parent.parent / "assets" / "terminal.svg"
BRASILIA = timezone(timedelta(hours=-3))

PAPEL, BARRA = "#0b0909", "#171212"
TINTA, TINTA_2, APAGADO = "#f2ebe6", "#b9aea8", "#7a6e69"
LINHA, DESTAQUE = "#2a2222", "#ff3b3b"
MONO = "'Geist Mono', ui-monospace, 'SF Mono', Menlo, 'Cascadia Mono', 'DejaVu Sans Mono', Consolas, monospace"

LARGURA = 900
MARGEM = 28
FONTE = 15
CHAR = 9  # largura de cada caractere; textLength garante isso em qualquer fonte monoespaçada
ALTURA_LINHA = 23
TOPO = 72
COLUNAS = (LARGURA - 2 * MARGEM) // CHAR


def api(caminho: str):
    req = urllib.request.Request(f"https://api.github.com{caminho}", headers={"Accept": "application/vnd.github+json"})
    if token := os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def commits_recentes(qtd: int = 4) -> list[dict]:
    repos = api(f"/users/{USUARIO}/repos?type=owner&per_page=100")
    achados = []
    for repo in repos:
        if repo["fork"] or repo["name"] in IGNORAR:
            continue
        try:
            lista = api(f"/repos/{USUARIO}/{repo['name']}/commits?author={USUARIO}&per_page=5")
        except Exception:
            continue
        for c in lista:
            achados.append({
                "sha": c["sha"][:7],
                "repo": repo["name"],
                "mensagem": c["commit"]["message"].splitlines()[0],
                "data": datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00")),
            })
    achados.sort(key=lambda c: c["data"], reverse=True)
    return achados[:qtd]


def ha_quanto(data: datetime, agora: datetime) -> str:
    seg = max(0, (agora - data).total_seconds())
    if seg < 3600:
        return f"há {max(1, int(seg // 60))} min"
    if seg < 86400:
        return f"há {int(seg // 3600)} h"
    dias = int(seg // 86400)
    if dias < 14:
        return "há 1 dia" if dias == 1 else f"há {dias} dias"
    if dias < 60:
        return f"há {dias // 7} sem"
    return f"há {dias // 30} meses"


def cortar(texto: str, n: int) -> str:
    return texto if len(texto) <= n else texto[: n - 1] + "…"


def montar_linhas(commits: list[dict], agora: datetime) -> list[tuple]:
    """Cada linha é (tipo, [(texto, cor), ...]). Tipo 'cmd' é digitado; 'out' aparece de uma vez."""
    L = []

    def cmd(t):
        L.append(("cmd", [("$ ", DESTAQUE), (t, TINTA)]))

    def out(*partes):
        L.append(("out", list(partes)))

    cmd("whoami")
    out(("thiago brito · dev fullstack · brasília, df", TINTA))
    cmd("cat agora.txt")
    out(("→ ", DESTAQUE), ("estagiário de desenvolvimento na CDS Solutions", TINTA_2))
    out(("→ ", DESTAQUE), ("integro as APIs do Cora, Itaú, Santander e C6 Bank aos sistemas da empresa", TINTA_2))
    out(("→ ", DESTAQUE), ("cursando Análise e Desenvolvimento de Sistemas na Católica de Brasília", TINTA_2))
    cmd("cat stack.txt")
    for area, itens in [
        ("back ", "java · spring boot · python"),
        ("front", "typescript · react · next.js · angular"),
        ("dados", "postgresql · mysql · mongodb"),
        ("infra", "docker · linux · git · github actions"),
    ]:
        out((area + "  ", DESTAQUE), (itens, TINTA_2))
    cmd("git log --recentes")
    if commits:
        larg_repo = min(24, max(len(c["repo"]) for c in commits))
        for c in commits:
            quando = ha_quanto(c["data"], agora)
            espaco_msg = COLUNAS - 7 - 2 - larg_repo - 2 - 2 - len(quando)
            msg = cortar(c["mensagem"], espaco_msg).ljust(espaco_msg)
            out((c["sha"] + "  ", DESTAQUE), (cortar(c["repo"], larg_repo).ljust(larg_repo) + "  ", TINTA),
                (msg + "  ", TINTA_2), (quando, APAGADO))
    else:
        out(("(sem commits públicos recentes)", APAGADO))
    L.append(("prompt", [("$ ", DESTAQUE)]))
    return L


def svg(linhas: list[tuple], agora: datetime) -> str:
    altura = TOPO + len(linhas) * ALTURA_LINHA + 24
    partes, t = [], 0.6
    cursor_anims = []

    for i, (tipo, segmentos) in enumerate(linhas):
        y = TOPO + i * ALTURA_LINHA
        texto_total = "".join(s for s, _ in segmentos)
        largura_txt = len(texto_total) * CHAR
        spans, col = [], 0
        for s, cor in segmentos:
            if s:
                spans.append(
                    f'<text x="{MARGEM + col * CHAR}" y="{y}" fill="{cor}" textLength="{len(s) * CHAR}" '
                    f'lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(s)}</text>'
                )
            col += len(s)

        if tipo == "cmd":
            prefixo = 2  # "$ " aparece antes de digitar
            n = len(texto_total) - prefixo
            dur = max(0.25, n * 0.06)
            valores = ";".join(str((prefixo + k) * CHAR) for k in range(n + 1))
            partes.append(
                f'<clipPath id="c{i}"><rect x="{MARGEM}" y="{y - FONTE}" height="{ALTURA_LINHA}" width="0">'
                f'<set attributeName="width" to="{prefixo * CHAR}" begin="{t:.2f}s" fill="freeze"/>'
                f'<animate attributeName="width" values="{valores}" calcMode="discrete" begin="{t + 0.25:.2f}s" '
                f'dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
                f'<g clip-path="url(#c{i})">{"".join(spans)}</g>'
            )
            xs = ";".join(str(MARGEM + (prefixo + k) * CHAR) for k in range(n + 1))
            cursor_anims.append(
                f'<set attributeName="y" to="{y - FONTE + 2}" begin="{t:.2f}s" fill="freeze"/>'
                f'<set attributeName="x" to="{MARGEM + prefixo * CHAR}" begin="{t:.2f}s" fill="freeze"/>'
                f'<animate attributeName="x" values="{xs}" calcMode="discrete" begin="{t + 0.25:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'
            )
            t += 0.25 + dur + 0.35
        else:
            partes.append(
                f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>{"".join(spans)}</g>'
            )
            if tipo == "prompt":
                cursor_anims.append(
                    f'<set attributeName="y" to="{y - FONTE + 2}" begin="{t:.2f}s" fill="freeze"/>'
                    f'<set attributeName="x" to="{MARGEM + largura_txt}" begin="{t:.2f}s" fill="freeze"/>'
                )
            t += 0.12

    atualizado = agora.astimezone(BRASILIA).strftime("%d/%m %H:%M")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGURA} {altura}" width="{LARGURA}" height="{altura}" role="img" aria-label="Terminal com quem sou, o que faço hoje, minha stack e meus commits mais recentes">
  <title>thiago@brasilia: ~</title>
  <style>
    .cursor {{ animation: piscar 1s steps(1) infinite; }}
    @keyframes piscar {{ 50% {{ opacity: 0; }} }}
  </style>
  <rect x="1" y="1" width="{LARGURA - 2}" height="{altura - 2}" rx="12" fill="{PAPEL}" stroke="{LINHA}" stroke-width="1.5"/>
  <path d="M1 13 a12 12 0 0 1 12 -12 H{LARGURA - 13} a12 12 0 0 1 12 12 V38 H1 Z" fill="{BARRA}"/>
  <line x1="1" y1="38" x2="{LARGURA - 1}" y2="38" stroke="{LINHA}"/>
  <circle cx="24" cy="20" r="6" fill="#ff5f57"/><circle cx="44" cy="20" r="6" fill="#febc2e"/><circle cx="64" cy="20" r="6" fill="#28c840"/>
  <g font-family="{MONO}" font-size="12.5">
    <text x="{LARGURA / 2}" y="24" fill="{TINTA_2}" text-anchor="middle">thiago@brasilia: ~</text>
    <text x="{LARGURA - 20}" y="24" fill="{APAGADO}" text-anchor="end">atualizado {atualizado}</text>
  </g>
  <g font-family="{MONO}" font-size="{FONTE}">
    {"".join(partes)}
  </g>
  <rect class="cursor" x="{MARGEM}" y="{TOPO - FONTE + 2}" width="{CHAR}" height="{FONTE + 3}" fill="{DESTAQUE}" opacity=".9">{"".join(cursor_anims)}</rect>
</svg>
"""


def main() -> None:
    agora = datetime.now(timezone.utc)
    try:
        commits = commits_recentes()
    except Exception as erro:  # sem rede ou limite da API: mantém o terminal que já existe
        print("não consegui buscar os commits:", erro)
        if SAIDA.exists():
            return
        commits = []
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(svg(montar_linhas(commits, agora), agora), encoding="utf-8")
    print(f"terminal.svg gerado com {len(commits)} commits")


if __name__ == "__main__":
    main()
