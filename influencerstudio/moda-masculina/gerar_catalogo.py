#!/usr/bin/env python3
"""Regenera produtos.json a partir das pastas finais de moda, sem perder dados.
Uso: python3 gerar_catalogo.py [pasta_moda]  (padrao: ~/workspace/ms-shopee/moda)
Le <look>/final/vertical.md (titulo/produtos/links de afiliado), copia foto/video
para media/, injeta as cores disponiveis de cada produto (consultadas na Shopee
em 2026-12-21) e PRESERVA foto/video/video_preview/titulo ja existentes no
produtos.json (links do Drive nao sao apagados numa regeneracao)."""
import json, pathlib, shutil, sys, re, unicodedata
moda = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path.home()/"workspace/ms-shopee/moda"
aqui = pathlib.Path(__file__).parent
# Cores/variacoes por produto (Shopee, 2026-12-21). Boné NY: variacoes por codigo, sem nome de cor.
CORES = [
    ("oculos redondo", ["preto","marrom","azul","verde","rosa","branco","vermelho","roxo","dourado","prata"]),
    ("juliet", ["lente preta","lente dourada","lente prata","lente azul"]),
    ("kit relogio", ["dourado","prata"]),
    ("jeans", ["grafite","preto","bege","gelo"]),
    ("jaqueta", ["preta"]),
    ("maleta", ["preta"]),
    ("camisa", ["branca"]),
    ("bone", []),
]
def cores_de(nome):
    n = "".join(c for c in unicodedata.normalize("NFKD", nome.lower()) if not unicodedata.combining(c))
    for chave, cores in CORES:
        if chave in n: return cores
    return []
antigo = {}
if (aqui/"produtos.json").exists():
    antigo = {i["slug"]: i for i in json.loads((aqui/"produtos.json").read_text())}
itens = []
for look in sorted(p for p in moda.glob("look-*") if p.is_dir()):
    foto = look/"imagens/look-aprovado.webp"
    videos = sorted((look/"final").glob("vertical*.mp4"))
    texto = (look/"final/vertical.md").read_text() if (look/"final/vertical.md").exists() else ""
    dest = aqui/"media"/look.name; dest.mkdir(parents=True, exist_ok=True)
    if foto.exists(): shutil.copy(foto, dest/"foto.webp")
    if videos: shutil.copy(videos[0], dest/"vertical.mp4")
    # TODOS os produtos da lista "- **Produto**: link" do vertical.md
    links = [{"nome": m.group(1).strip(), "link": m.group(2), "cores": cores_de(m.group(1))}
             for m in re.finditer(r"^- \*\*(.+?)\*\*(?: \([^)]*\))?: (https://s\.shopee\.com\.br/\S+)", texto, re.M)]
    prev = antigo.get(look.name, {})
    titulo = re.search(r"^# (.+)$", texto, re.M)
    item = {"slug": look.name,
            "titulo": prev.get("titulo") or (titulo.group(1) if titulo else look.name.replace("-"," ").title()),
            "foto": prev.get("foto") or f"media/{look.name}/foto.webp",
            "video": prev.get("video") or f"media/{look.name}/vertical.mp4",
            "produtos": links, "texto": texto}
    if prev.get("video_preview"): item["video_preview"] = prev["video_preview"]
    itens.append(item)
(aqui/"produtos.json").write_text(json.dumps(itens, ensure_ascii=False, indent=2))
print(f"{len(itens)} looks -> produtos.json")
