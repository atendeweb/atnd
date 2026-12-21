#!/usr/bin/env python3
"""Regenera produtos.json + media/ a partir das pastas finais de moda.
Uso: python3 gerar_catalogo.py [pasta_moda]  (padrão: ~/workspace/ms-shopee/moda)
Lê cada <look>/final/vertical.md (texto/links), <look>/imagens/look-aprovado.webp (foto)
e o vídeo vertical em <look>/final/ (vertical.mp4 ou vertical-*.mp4)."""
import json, pathlib, shutil, sys, re
moda = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path.home()/"workspace/ms-shopee/moda"
aqui = pathlib.Path(__file__).parent
itens = []
for look in sorted(p for p in moda.glob("look-*") if p.is_dir()):
    foto = look/"imagens/look-aprovado.webp"
    videos = sorted((look/"final").glob("vertical*.mp4"))
    texto = (look/"final/vertical.md").read_text() if (look/"final/vertical.md").exists() else ""
    dest = aqui/"media"/look.name; dest.mkdir(parents=True, exist_ok=True)
    if foto.exists(): shutil.copy(foto, dest/"foto.webp")
    if videos: shutil.copy(videos[0], dest/"vertical.mp4")
    links = [{"nome": m.group(1).strip(), "link": m.group(2)} for m in re.finditer(r"([A-Za-zÀ-ÿ ]+?)\s+(https://s\.shopee\.com\.br/\S+)", texto)]
    itens.append({"slug": look.name, "titulo": look.name.replace("-"," ").title(),
                  "foto": f"media/{look.name}/foto.webp", "video": f"media/{look.name}/vertical.mp4",
                  "produtos": links, "texto": texto})
(aqui/"produtos.json").write_text(json.dumps(itens, ensure_ascii=False, indent=2))
print(f"{len(itens)} looks -> produtos.json")
