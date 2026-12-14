"""Soma as instalações das extensões (VS Code Marketplace + Open VSX) e gera o painel do perfil.

Gera profile/instalacoes.png com Chrome headless. Se a busca falhar (total zero),
mantém a imagem anterior.
"""
import json
import os
import shutil
import subprocess
import sys
import urllib.request

EXTENSOES = [
    # id na loja, nome, cor da barra
    ("reflect-android", "Reflect", "#3D5AFE"),
    ("kit-dev-brasil", "Kit Dev Brasil", "#1F9D5C"),
    ("caret-midnight", "Caret Midnight", "#7AA2F7"),
    ("phpstorm-look", "PhpStorm Look", "#B345F1"),
]
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAIDA = os.path.join(RAIZ, "profile", "instalacoes.png")


def http_json(url, dados=None):
    req = urllib.request.Request(url, data=dados, headers={
        "Content-Type": "application/json",
        "Accept": "application/json;api-version=7.1-preview.1",
        "User-Agent": "perfil-085oficina",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except Exception as erro:  # loja fora do ar ou extensão ausente
        print("falhou", url, erro)
        return {}


def instalacoes_vscode(ext):
    corpo = json.dumps({"filters": [{"criteria": [{"filterType": 7, "value": f"GabrielCordeiro.{ext}"}]}],
                        "flags": 256}).encode()
    d = http_json("https://marketplace.visualstudio.com/_apis/public/gallery/extensionquery", corpo)
    try:
        stats = d["results"][0]["extensions"][0]["statistics"]
        return int(next(s["value"] for s in stats if s["statisticName"] == "install"))
    except (KeyError, IndexError, StopIteration):
        return 0


def instalacoes_openvsx(ext):
    return int(http_json(f"https://open-vsx.org/api/GabrielCordeiro/{ext}").get("downloadCount", 0))


def br(n):
    return f"{n:,}".replace(",", ".")


def html(total, partes):
    maior = max(n for _, n, _ in partes) or 1
    linhas = "".join(f"""
      <div class="ln">
        <span class="nm">{nome}</span>
        <div class="trilho"><div class="barra" style="width:{max(n / maior * 100, 1.5):.1f}%;background:{cor}"></div></div>
        <span class="vl">{br(n)}</span>
      </div>""" for nome, n, cor in partes)
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Saira+Stencil+One&family=Archivo:wdth,wght@62..125,800;62..125,900&family=Figtree:wght@500;700;800&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:transparent}}
body{{font-family:Figtree,sans-serif;-webkit-font-smoothing:antialiased}}
.card{{width:1600px;height:330px;border-radius:36px;background:#0A0A0A;position:relative;overflow:hidden;display:flex;align-items:center;padding:0 72px}}
.card:before{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(-45deg,transparent 0 22px,rgba(255,194,14,.035) 22px 44px)}}
.fita{{position:absolute;left:0;top:0;bottom:0;width:18px;background:repeating-linear-gradient(-45deg,#FFC20E 0 18px,#0A0A0A 18px 36px)}}
.esq{{position:relative;display:flex;align-items:center;gap:36px;flex:none}}
.num{{font-family:'Saira Stencil One';font-size:210px;line-height:1;color:#FFC20E;letter-spacing:-4px;transform:rotate(-2deg)}}
.lbl b{{display:block;font-family:Archivo;font-stretch:90%;font-weight:900;font-size:60px;line-height:1;color:#F4F4F0;text-transform:uppercase}}
.lbl span{{display:block;font-size:22px;color:#9A9A92;font-weight:700;margin-top:14px;line-height:1.35}}
.dir{{position:relative;flex:1;display:flex;flex-direction:column;gap:22px;margin-left:56px;padding-left:48px;border-left:3px dashed #33332E}}
.ln{{display:grid;grid-template-columns:190px 1fr 80px;align-items:center;gap:20px}}
.nm{{font-weight:800;font-size:25px;color:#F4F4F0}}
.trilho{{height:26px;border-radius:8px;background:#1C1C19;overflow:hidden}}
.barra{{height:100%;border-radius:8px}}
.vl{{font-family:Archivo;font-weight:900;font-size:30px;color:#F4F4F0;text-align:right}}
</style></head><body>
<div class="card"><div class="fita"></div>
  <div class="esq"><div class="num">{br(total)}</div>
    <div class="lbl"><b>instalações</b><span>nas extensões da 085, somando<br>VS Code Marketplace e Open VSX</span></div></div>
  <div class="dir">{linhas}</div>
</div></body></html>"""


def chrome():
    for c in ("google-chrome", "google-chrome-stable", "chromium",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if shutil.which(c) or os.path.exists(c):
            return c
    sys.exit("Chrome não encontrado")


def main():
    partes = []
    for ext, nome, cor in EXTENSOES:
        vs, ov = instalacoes_vscode(ext), instalacoes_openvsx(ext)
        print(f"{ext}: vscode={vs} openvsx={ov}")
        partes.append((nome, vs + ov, cor))
    total = sum(n for _, n, _ in partes)
    print("total:", total)
    if total == 0:
        print("total zerado, mantendo a imagem anterior")
        return
    pagina = os.path.join(RAIZ, ".github", "scripts", "_instalacoes.html")
    with open(pagina, "w") as f:
        f.write(html(total, partes))
    tmp = SAIDA + ".tmp.png"
    subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    "--default-background-color=00000000", "--force-device-scale-factor=1.5",
                    "--window-size=1600,330", "--virtual-time-budget=8000",
                    f"--screenshot={tmp}", "file://" + pagina], check=True, capture_output=True, timeout=120)
    os.replace(tmp, SAIDA)
    os.remove(pagina)


if __name__ == "__main__":
    main()
