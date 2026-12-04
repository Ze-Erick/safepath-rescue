import math
import random

import pygame


# ============================================================
# PALETA
# ============================================================

COR_FUMACA_CLARA = (155, 162, 170)
COR_FUMACA_MEDIA = (101, 108, 116)
COR_FUMACA_ESCURA = (61, 66, 72)

COR_FOGO_AMARELO = (255, 210, 55)
COR_FOGO_LARANJA = (247, 126, 41)
COR_FOGO_VERMELHO = (220, 56, 38)

COR_CALOR = (255, 102, 45)
COR_RISCO = (223, 66, 58)

COR_ROTA = (53, 218, 129)
COR_ROTA_BRILHO = (119, 255, 185)

COR_OBSTACULO = (132, 82, 43)
COR_OBSTACULO_CLARO = (181, 117, 66)
COR_OBSTACULO_ESCURO = (75, 43, 24)

COR_TEXTO = (241, 244, 246)


# ============================================================
# GEOMETRIA
# ============================================================

def centro_celula(
    posicao,
    origem_x,
    origem_y,
    tamanho,
):
    linha, coluna = posicao

    return (
        origem_x
        + coluna * tamanho
        + tamanho / 2,
        origem_y
        + linha * tamanho
        + tamanho / 2,
    )


def retangulo_celula(
    posicao,
    origem_x,
    origem_y,
    tamanho,
):
    linha, coluna = posicao

    return pygame.Rect(
        origem_x + coluna * tamanho,
        origem_y + linha * tamanho,
        tamanho,
        tamanho,
    )


# ============================================================
# FUMACA ANIMADA
# ============================================================

def desenhar_fumaca(
    tela,
    posicao,
    origem_x,
    origem_y,
    tamanho,
    intensidade,
    tempo_ms,
):
    x, y = centro_celula(
        posicao,
        origem_x,
        origem_y,
        tamanho,
    )

    intensidade = max(
        0,
        min(100, intensidade),
    )

    quantidade = max(
        3,
        int(intensidade / 12),
    )

    superficie = pygame.Surface(
        tela.get_size(),
        pygame.SRCALPHA,
    )

    randomizador = random.Random(
        posicao[0] * 1000
        + posicao[1] * 100
    )

    for indice in range(quantidade):
        fase = (
            tempo_ms * 0.0007
            + indice * 0.71
        )

        deslocamento_x = (
            math.sin(fase * 1.8)
            * tamanho
            * 0.22
        )

        deslocamento_y = (
            math.cos(fase * 1.1)
            * tamanho
            * 0.15
        )

        deslocamento_x += randomizador.uniform(
            -tamanho * 0.22,
            tamanho * 0.22,
        )

        deslocamento_y += randomizador.uniform(
            -tamanho * 0.20,
            tamanho * 0.20,
        )

        raio = int(
            tamanho
            * (
                0.12
                + intensidade / 650
            )
        )

        alpha = int(
            35
            + intensidade * 0.75
        )

        tonalidades = [
            COR_FUMACA_CLARA,
            COR_FUMACA_MEDIA,
            COR_FUMACA_ESCURA,
        ]

        cor = tonalidades[
            indice % len(tonalidades)
        ]

        pygame.draw.circle(
            superficie,
            (
                *cor,
                min(150, alpha),
            ),
            (
                int(x + deslocamento_x),
                int(y + deslocamento_y),
            ),
            max(5, raio),
        )

    tela.blit(
        superficie,
        (0, 0),
    )


# ============================================================
# INCENDIO
# ============================================================

def desenhar_chama(
    tela,
    x,
    y,
    escala,
    tempo_ms,
    fase=0.0,
):
    oscilacao = math.sin(
        tempo_ms * 0.009 + fase
    )

    altura = int(
        30 * escala
        + oscilacao * 5 * escala
    )

    largura = int(
        18 * escala
    )

    pontos_externos = [
        (
            int(x),
            int(y - altura),
        ),
        (
            int(x - largura),
            int(y + 8 * escala),
        ),
        (
            int(x),
            int(y + 13 * escala),
        ),
        (
            int(x + largura),
            int(y + 8 * escala),
        ),
    ]

    pygame.draw.polygon(
        tela,
        COR_FOGO_VERMELHO,
        pontos_externos,
    )

    pontos_medios = [
        (
            int(x + oscilacao * 3),
            int(y - altura * 0.72),
        ),
        (
            int(x - largura * 0.62),
            int(y + 7 * escala),
        ),
        (
            int(x),
            int(y + 10 * escala),
        ),
        (
            int(x + largura * 0.62),
            int(y + 7 * escala),
        ),
    ]

    pygame.draw.polygon(
        tela,
        COR_FOGO_LARANJA,
        pontos_medios,
    )

    pontos_internos = [
        (
            int(x),
            int(y - altura * 0.40),
        ),
        (
            int(x - largura * 0.28),
            int(y + 5 * escala),
        ),
        (
            int(x + largura * 0.28),
            int(y + 5 * escala),
        ),
    ]

    pygame.draw.polygon(
        tela,
        COR_FOGO_AMARELO,
        pontos_internos,
    )


def desenhar_incendio(
    tela,
    posicao,
    origem_x,
    origem_y,
    tamanho,
    intensidade,
    tempo_ms,
):
    x, y = centro_celula(
        posicao,
        origem_x,
        origem_y,
        tamanho,
    )

    intensidade = max(
        0,
        min(100, intensidade),
    )

    quantidade = max(
        1,
        int(intensidade / 35),
    )

    superficie_brilo = pygame.Surface(
        tela.get_size(),
        pygame.SRCALPHA,
    )

    pygame.draw.circle(
        superficie_brilo,
        (
            *COR_FOGO_LARANJA,
            int(25 + intensidade * 0.45),
        ),
        (
            int(x),
            int(y),
        ),
        int(
            tamanho
            * (
                0.45
                + intensidade / 350
            )
        ),
    )

    tela.blit(
        superficie_brilo,
        (0, 0),
    )

    for indice in range(quantidade):
        deslocamento = (
            indice
            - (quantidade - 1) / 2
        ) * tamanho * 0.25

        desenhar_chama(
            tela,
            x + deslocamento,
            y + tamanho * 0.10,
            escala=0.55,
            tempo_ms=tempo_ms,
            fase=indice * 1.3,
        )


# ============================================================
# ONDAS DE CALOR
# ============================================================

def desenhar_ondas_calor(
    tela,
    posicao,
    origem_x,
    origem_y,
    tamanho,
    intensidade,
    tempo_ms,
):
    if intensidade < 45:
        return

    x, y = centro_celula(
        posicao,
        origem_x,
        origem_y,
        tamanho,
    )

    superficie = pygame.Surface(
        tela.get_size(),
        pygame.SRCALPHA,
    )

    for indice in range(3):
        raio = (
            tamanho * 0.25
            + indice * 9
            + math.sin(
                tempo_ms * 0.004
                + indice
            ) * 3
        )

        pygame.draw.circle(
            superficie,
            (
                *COR_CALOR,
                max(
                    15,
                    int(
                        intensidade * 0.35
                        - indice * 9
                    ),
                ),
            ),
            (
                int(x),
                int(y),
            ),
            int(raio),
            2,
        )

    tela.blit(
        superficie,
        (0, 0),
    )


# ============================================================
# ZONA DE RISCO
# ============================================================

def desenhar_zona_risco(
    tela,
    posicao,
    origem_x,
    origem_y,
    tamanho,
    risco,
    tempo_ms,
):
    if risco <= 25:
        return

    retangulo = retangulo_celula(
        posicao,
        origem_x,
        origem_y,
        tamanho,
    )

    pulsacao = (
        0.65
        + 0.35
        * (
            1
            + math.sin(
                tempo_ms * 0.005
            )
        ) / 2
    )

    alpha = int(
        min(
            105,
            risco * 0.82 * pulsacao,
        )
    )

    superficie = pygame.Surface(
        (
            tamanho,
            tamanho,
        ),
        pygame.SRCALPHA,
    )

    pygame.draw.rect(
        superficie,
        (
            *COR_RISCO,
            alpha,
        ),
        pygame.Rect(
            3,
            3,
            tamanho - 6,
            tamanho - 6,
        ),
        border_radius=8,
    )

    tela.blit(
        superficie,
        retangulo.topleft,
    )


# ============================================================
# ROTA LUMINOSA
# ============================================================

def desenhar_rota_luminosa(
    tela,
    caminho,
    origem_x,
    origem_y,
    tamanho,
    tempo_ms,
):
    if not caminho or len(caminho) < 2:
        return

    pontos = [
        centro_celula(
            posicao,
            origem_x,
            origem_y,
            tamanho,
        )
        for posicao in caminho
    ]

    superficie = pygame.Surface(
        tela.get_size(),
        pygame.SRCALPHA,
    )

    pygame.draw.lines(
        superficie,
        (
            *COR_ROTA,
            70,
        ),
        False,
        pontos,
        12,
    )

    pygame.draw.lines(
        superficie,
        (
            *COR_ROTA,
            235,
        ),
        False,
        pontos,
        4,
    )

    deslocamento = (
        tempo_ms // 180
    ) % len(pontos)

    for indice, ponto in enumerate(pontos):
        ativo = (
            indice == deslocamento
        )

        raio = (
            7
            if ativo
            else 4
        )

        cor = (
            COR_ROTA_BRILHO
            if ativo
            else COR_ROTA
        )

        pygame.draw.circle(
            superficie,
            (
                *cor,
                255,
            ),
            (
                int(ponto[0]),
                int(ponto[1]),
            ),
            raio,
        )

    tela.blit(
        superficie,
        (0, 0),
    )


# ============================================================
# OBSTACULO DINAMICO
# ============================================================

def desenhar_obstaculo_dinamico(
    tela,
    posicao,
    origem_x,
    origem_y,
    tamanho,
    fonte,
    tempo_ms,
):
    retangulo = retangulo_celula(
        posicao,
        origem_x,
        origem_y,
        tamanho,
    )

    sombra = pygame.Surface(
        (
            tamanho,
            tamanho,
        ),
        pygame.SRCALPHA,
    )

    pygame.draw.ellipse(
        sombra,
        (0, 0, 0, 75),
        pygame.Rect(
            8,
            tamanho - 21,
            tamanho - 16,
            15,
        ),
    )

    tela.blit(
        sombra,
        retangulo.topleft,
    )

    inclinacao = math.sin(
        tempo_ms * 0.003
    ) * 2

    movel = pygame.Rect(
        retangulo.x + 7,
        retangulo.y + 11 + int(inclinacao),
        tamanho - 14,
        tamanho - 22,
    )

    pygame.draw.rect(
        tela,
        COR_OBSTACULO_ESCURO,
        movel.inflate(5, 5),
        border_radius=7,
    )

    pygame.draw.rect(
        tela,
        COR_OBSTACULO,
        movel,
        border_radius=6,
    )

    pygame.draw.rect(
        tela,
        COR_OBSTACULO_CLARO,
        pygame.Rect(
            movel.x + 5,
            movel.y + 5,
            movel.width - 10,
            7,
        ),
        border_radius=3,
    )

    pygame.draw.line(
        tela,
        COR_OBSTACULO_ESCURO,
        (
            movel.centerx,
            movel.y + 6,
        ),
        (
            movel.centerx,
            movel.bottom - 5,
        ),
        2,
    )

    texto = fonte.render(
        "BLOQUEIO",
        True,
        COR_TEXTO,
    )

    placa = texto.get_rect(
        center=(
            retangulo.centerx,
            retangulo.top + 7,
        )
    )

    tela.blit(
        texto,
        placa,
    )