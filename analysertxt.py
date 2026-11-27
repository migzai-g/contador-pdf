from collections import Counter
from pathlib import Path
from pypdf import PdfReader
import re
import sys


pastadownloads = Path.home() / "Downloads"
nomepdf = input("Nome do PDF: ").strip(" \"'")

if nomepdf.lower().endswith(".pdf"):
    nomepdf = nomepdf[:-4]

localpdf = []
if nomepdf:
    pdfsencontrados = list(pastadownloads.glob("*.[pP][dD][fF]"))
    for arquivo in pdfsencontrados:
        if nomepdf.lower() in arquivo.name.lower():
            localpdf.append(arquivo)

pdfescolhido = None

if not localpdf:
    print(f"Não encontrado '{nomepdf}' em {pastadownloads}, verifique a grafia.")
elif len(localpdf) == 1:
    pdfescolhido = localpdf[0]
else:
    for i, arquivo in enumerate(localpdf, start=1):
        print(f"[{i}] {arquivo.name}")
    try:
        numero = int(input("Qual deseja abrir? ")) - 1
        if 0 <= numero < len(localpdf):
            pdfescolhido = localpdf[numero]
        else:
            print(f"Erro: escolha um número entre 1 e {len(localpdf)}.")
    except ValueError:
        print("Erro: digite um número inteiro válido.")

if not pdfescolhido:
    sys.exit("Nenhum PDF foi escolhido. Encerrando o programa.")

print(f"\nAbrindo: {pdfescolhido.name}\n")
leitor = PdfReader(pdfescolhido)

paginas_texto = [pagina.extract_text() or "" for pagina in leitor.pages]

vazias = 0
for texto in paginas_texto:
    if not texto.strip():
        vazias += 1

texto_final = "\n".join(paginas_texto)

print(f"Páginas lidas: {len(paginas_texto)} de {len(leitor.pages)}")
print(f"Páginas vazias: {vazias}")
print(f"Tamanho do texto: {len(texto_final)} caracteres")
print(texto_final[:300])

palavras = re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", texto_final.lower())
contagem = Counter(palavras)

top30 = contagem.most_common(30)
for palavra, qtd in top30:
    print(f"{palavra}: {qtd}")