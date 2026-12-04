import math

import pygame

from personagens_v3 import VITIMA_ATENDIDA
from personagens_v3 import desenhar_vitima_humanizada


COR_ESTRUTURA = (62, 79, 94)
COR_ESTRUTURA_CLARA = (105, 132, 151)
COR_COLCHAO = (190, 215, 223)
COR_RODA = (24, 28, 32)
COR_LUZ = (53, 210, 123)
COR_ENGATE = (127, 138, 147)
COR_SOMBRA = (0, 0, 0, 70)


def desenhar_modulo_transportando_vitima(
    tela,
    drone_x,
    drone_y,
    angulo,
    tempo_ms,
    escala=0.75,
):
    """
    Desenha o modulo de resgate rebocado pelo Drone SafePath.

    O modulo fica na direcao oposta ao movimento do drone.
    """

    direcao_x = math.cos(angulo)
    direcao_y = math.sin(angulo)

    distancia_modulo = 40 * escala

    modulo_x = (
        drone_x
        - direcao_x * distancia_modulo
    )

    modulo_y = (
        drone_y
        - direcao_y * distancia_modulo
    )

    largura = int(38 * escala)
    altura = int(24 * escala)

    area = pygame.Rect(
        int(modulo_x - largura / 2),
        int(modulo_y - altura / 2),
        largura,
        altura,
    )

    # Engate.
    pygame.draw.line(
        tela,
        COR_ENGATE,
        (
            int(
                drone_x
                - direcao_x * 18 * escala
            ),
            int(
                drone_y
                - direcao_y * 18 * escala
            ),
        ),
        (
            int(
                modulo_x
                + direcao_x * largura * 0.40
            ),
            int(
                modulo_y
                + direcao_y * altura * 0.40
            ),
        ),
        max(
            2,
            int(3 * escala),
        ),
    )

    # Sombra.
    superficie_sombra = pygame.Surface(
        (
            largura + 14,
            altura + 14,
        ),
        pygame.SRCALPHA,
    )

    pygame.draw.ellipse(
        superficie_sombra,
        COR_SOMBRA,
        pygame.Rect(
            6,
            8,
            largura,
            altura,
        ),
    )

    tela.blit(
        superficie_sombra,
        (
            area.x - 6,
            area.y - 5,
        ),
    )

    # Rodas.
    pygame.draw.circle(
        tela,
        COR_RODA,
        (
            area.left + 7,
            area.bottom,
        ),
        max(
            3,
            int(5 * escala),
        ),
    )

    pygame.draw.circle(
        tela,
        COR_RODA,
        (
            area.right - 7,
            area.bottom,
        ),
        max(
            3,
            int(5 * escala),
        ),
    )

    # Estrutura.
    pygame.draw.rect(
        tela,
        COR_ESTRUTURA,
        area,
        border_radius=7,
    )

    pygame.draw.rect(
        tela,
        COR_ESTRUTURA_CLARA,
        area.inflate(-6, -5),
        border_radius=5,
    )

    colchao = area.inflate(
        -10,
        -8,
    )

    pygame.draw.rect(
        tela,
        COR_COLCHAO,
        colchao,
        border_radius=5,
    )

    # Luz de resgate.
    pulsacao = (
        0.7
        + 0.3
        * (
            1
            + math.sin(
                tempo_ms * 0.008
            )
        ) / 2
    )

    pygame.draw.circle(
        tela,
        COR_LUZ,
        (
            area.centerx,
            area.top + 4,
        ),
        max(
            2,
            int(
                4
                * escala
                * pulsacao
            ),
        ),
    )

    # Vítima reduzida sobre o módulo.
    desenhar_vitima_humanizada(
        tela,
        x=modulo_x,
        y=modulo_y,
        estado=VITIMA_ATENDIDA,
        tempo_ms=tempo_ms,
        escala=0.28,
        angulo=angulo,
    )

    return (
        modulo_x,
        modulo_y,
    )