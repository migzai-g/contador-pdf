from collections import Counter
from pathlib import Path
from pypdf import PdfReader
import re

pastadownloads = Path.home() / "Downloads" 
nomepdf = input("Nome do PDF: ").strip(" \"'")

if nomepdf.lower().endswith(".pdf"):
    nomepdf = nomepdf [:-4]

localpdf = []
if nomepdf:
    pdfsencontrados = list(pastadownloads.glob("*.[pP][dD][fF]"))
    for arquivo in pdfsencontrados:
        if nomepdf.lower() in arquivo.name.lower():
            localpdf.append(arquivo)
            

if len(localpdf[0]):
    print(f"Arquivo(s) encontrado(s): {localpdf}, Qual deseja abrir: [1] {localpdf[0]}, [2] {localpdf[1]}")

try:
    entrada = int(input("[1] [2] [3]"))
    nunero = int(entrada - 1)
except ValueError:
    print(f"Erro: digite um número inteiro válido.")
else:
    print(f"Não encontrado '{nomepdf}' em {pastadownloads}, verifique a grafia")

pdfescolhido = localpdf


