"""Lê os códigos ativos do Try Hard Guides e reescreve o codes.json."""
import json, re, sys, urllib.request
from html.parser import HTMLParser

URL = "https://tryhardguides.com/weak-legacy-2-codes/"

class Tabelas(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tabelas, self.celula = [], None
    def handle_starttag(self, tag, attrs):
        if tag == "table": self.tabelas.append([])
        elif tag == "tr" and self.tabelas: self.tabelas[-1].append([])
        elif tag in ("td", "th"): self.celula = []
    def handle_data(self, data):
        if self.celula is not None: self.celula.append(data)
    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.celula is not None:
            if self.tabelas and self.tabelas[-1]:
                self.tabelas[-1][-1].append(" ".join("".join(self.celula).split()))
            self.celula = None

def extrair(html):
    p = Tabelas()
    p.feed(html)
    for t in p.tabelas:
        if not t: continue
        topo = [c.lower() for c in t[0]]
        if "code" not in topo or "reward" not in topo: continue
        i, j = topo.index("code"), topo.index("reward")
        lista = []
        for linha in t[1:]:
            if len(linha) <= max(i, j): continue
            codigo = re.sub(r"\s*\(?\bNEW\b\)?$", "", linha[i]).strip()
            if codigo and " " not in codigo:
                lista.append({"code": codigo, "reward": linha[j]})
        return lista
    return []

def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    novos = extrair(urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace"))
    if len(novos) < 2:  # página mudou ou falhou: mantém a lista atual
        sys.exit("Não encontrei a tabela de códigos; nada foi alterado.")
    try:
        with open("codes.json", encoding="utf-8") as f:
            antigos = {c["code"]: c["reward"] for c in json.load(f)}
    except FileNotFoundError:
        antigos = {}
    for c in novos:  # preserva as recompensas já escritas em português
        c["reward"] = antigos.get(c["code"], c["reward"])
    with open("codes.json", "w", encoding="utf-8") as f:
        json.dump(novos, f, ensure_ascii=False, indent=2)
    print(len(novos), "códigos")

if __name__ == "__main__":
    main()
