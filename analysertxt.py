from collections import Counter
from pathlib import Path
from pypdf import PdfReader
import re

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

if pdfescolhido:
    print(f"Abrindo: {pdfescolhido}")

leitor = PdfReader(pdfescolhido)

paginas_total = len(leitor.pages)

print(paginas_total)

indice = 0
texto_pag = leitor.pages[60].extract_text()
print(texto_pag)