from __future__ import annotations

LIVRE=0
PAREDE=1
MOVEL=6

LINHAS=16
COLUNAS=22
BASE=(14,1)
VITIMA=(1,20)

# Casa intermediaria: maior que a residencia base, menor que a futura Blackout.
def criar_mapa_laboratorio_v45():
    mapa=[[LIVRE for _ in range(COLUNAS)] for _ in range(LINHAS)]
    for l in range(LINHAS):
        mapa[l][0]=PAREDE; mapa[l][COLUNAS-1]=PAREDE
    for c in range(COLUNAS):
        mapa[0][c]=PAREDE; mapa[LINHAS-1][c]=PAREDE
    # paredes verticais com portas reais
    for l in range(1,12):
        if l not in {4,10}: mapa[l][5]=PAREDE
    for l in range(1,15):
        if l not in {3,8,13}: mapa[l][11]=PAREDE
    for l in range(1,15):
        if l not in {5,11}: mapa[l][17]=PAREDE
    # paredes horizontais
    for c in range(1,11):
        if c not in {3,8}: mapa[6][c]=PAREDE
    for c in range(12,21):
        if c not in {14,19}: mapa[7][c]=PAREDE
    for c in range(1,17):
        if c not in {4,9,14}: mapa[12][c]=PAREDE
    # moveis coerentes
    for p in {(2,2),(2,3),(4,7),(4,8),(9,2),(9,3),(2,13),(2,14),(9,13),(10,15),(13,6),(13,7)}:
        mapa[p[0]][p[1]]=MOVEL
    return mapa

PORTAS_DINAMICAS={
    (4,5):"porta_sala_corredor",
    (10,5):"porta_cozinha_corredor",
    (3,11):"porta_escritorio",
    (8,11):"porta_corredor_central",
    (13,11):"porta_garagem",
    (5,17):"porta_quarto",
    (11,17):"porta_lavanderia",
}

MOVEIS_TOMBAVEIS={
    (2,2):[(3,2),(2,4)],
    (4,7):[(5,7),(4,9)],
    (9,2):[(10,2),(9,4)],
    (2,13):[(3,13),(2,15)],
    (9,13):[(10,13),(9,14)],
}

ZONAS_INCENDIO={
    "cozinha":{(8,1),(8,2),(8,3),(9,1),(9,2),(9,3),(10,1),(10,2),(10,3)},
    "lavanderia":{(9,18),(9,19),(10,18),(10,19),(11,18),(11,19)},
    "garagem":{(13,1),(13,2),(13,3),(14,1),(14,2),(14,3),(14,4)},
    "escritorio":{(1,12),(1,13),(1,14),(2,12),(2,13),(2,14)},
}

NOMES_COMODOS=[
    ("SALA",(1,1,4,5)),("JANTAR",(1,6,5,5)),("ESCRITORIO",(1,12,5,5)),("QUARTO",(1,18,6,3)),
    ("COZINHA",(7,1,5,4)),("CORREDOR",(7,6,5,5)),("BANHEIRO",(8,12,4,5)),("LAVANDERIA",(8,18,6,3)),
    ("GARAGEM",(13,1,2,10)),("BASE",(13,12,2,5)),
]
