import math

import pygame


# ============================================================
# CORES DO DRONE
# ============================================================

COR_DRONE_CORPO = (248, 179, 34)
COR_DRONE_CORPO_CLARO = (255, 209, 82)
COR_DRONE_CONTORNO = (32, 35, 39)

COR_RODA = (28, 31, 35)
COR_RODA_DETALHE = (79, 86, 94)

COR_SENSOR = (72, 214, 239)
COR_SENSOR_BRILHO = (181, 247, 255)

COR_LUZ_AGUARDANDO = (67, 142, 223)
COR_LUZ_MOVIMENTO = (53, 210, 123)
COR_LUZ_ATENCAO = (245, 199, 62)
COR_LUZ_CRITICO = (232, 67, 60)
COR_LUZ_RECALCULO = (163, 104, 224)
COR_LUZ_ATENDIMENTO = (239, 239, 230)
COR_LUZ_CONCLUIDA = (53, 230, 135)


# ============================================================
# CORES DA VITIMA
# ============================================================

COR_PELE = (218, 169, 126)
COR_CABELO = (78, 54, 39)

COR_ROUPA = (53, 112, 179)
COR_ROUPA_CLARA = (88, 150, 217)
COR_CALCA = (45, 57, 76)
COR_TENIS = (220, 224, 228)

COR_VITIMA_AGUARDANDO = (69, 151, 226)
COR_VITIMA_LOCALIZADA = (48, 202, 123)
COR_VITIMA_ATENDIDA = (56, 221, 139)

COR_CRUZ = (245, 247, 249)
COR_SOMBRA = (0, 0, 0, 75)


# ============================================================
# ESTADOS VISUAIS
# ============================================================

ESTADO_AGUARDANDO = "aguardando"
ESTADO_MOVIMENTO = "movimento"
ESTADO_ATENCAO = "atencao"
ESTADO_CRITICO = "critico"
ESTADO_RECALCULO = "recalculo"
ESTADO_ATENDIMENTO = "atendimento"
ESTADO_CONCLUIDA = "concluida"

VITIMA_AGUARDANDO = "aguardando"
VITIMA_LOCALIZADA = "localizada"
VITIMA_ATENDIDA = "atendida"


# ============================================================
# FUNCOES AUXILIARES
# ============================================================

def cor_luz_por_estado(estado):
    cores = {
        ESTADO_AGUARDANDO: COR_LUZ_AGUARDANDO,
        ESTADO_MOVIMENTO: COR_LUZ_MOVIMENTO,
        ESTADO_ATENCAO: COR_LUZ_ATENCAO,
        ESTADO_CRITICO: COR_LUZ_CRITICO,
        ESTADO_RECALCULO: COR_LUZ_RECALCULO,
        ESTADO_ATENDIMENTO: COR_LUZ_ATENDIMENTO,
        ESTADO_CONCLUIDA: COR_LUZ_CONCLUIDA,
    }

    return cores.get(
        estado,
        COR_LUZ_AGUARDANDO,
    )


def rotacionar_ponto(
    ponto_x,
    ponto_y,
    centro_x,
    centro_y,
    angulo,
):
    cosseno = math.cos(angulo)
    seno = math.sin(angulo)

    deslocamento_x = ponto_x - centro_x
    deslocamento_y = ponto_y - centro_y

    rotacionado_x = (
        deslocamento_x * cosseno
        - deslocamento_y * seno
        + centro_x
    )

    rotacionado_y = (
        deslocamento_x * seno
        + deslocamento_y * cosseno
        + centro_y
    )

    return (
        rotacionado_x,
        rotacionado_y,
    )


# ============================================================
# DRONE SAFEPATH
# ============================================================

def desenhar_drone_safepath(
    tela,
    x,
    y,
    angulo=-math.pi / 2,
    estado=ESTADO_AGUARDANDO,
    tempo_ms=0,
    escala=1.0,
):
    largura = int(48 * escala)
    altura = int(38 * escala)

    # Sombra.
    sombra = pygame.Surface(
        (
            largura + 30,
            altura + 30,
        ),
        pygame.SRCALPHA,
    )

    pygame.draw.ellipse(
        sombra,
        COR_SOMBRA,
        pygame.Rect(
            12,
            15,
            largura,
            altura - 4,
        ),
    )

    tela.blit(
        sombra,
        (
            int(x - largura / 2 - 15),
            int(y - altura / 2 - 10),
        ),
    )

    # Rodas.
    comprimento_roda = int(altura * 0.72)
    largura_roda = max(7, int(8 * escala))

    roda_esquerda = pygame.Rect(
        int(x - largura / 2 - largura_roda + 2),
        int(y - comprimento_roda / 2),
        largura_roda,
        comprimento_roda,
    )

    roda_direita = pygame.Rect(
        int(x + largura / 2 - 2),
        int(y - comprimento_roda / 2),
        largura_roda,
        comprimento_roda,
    )

    for roda in (
        roda_esquerda,
        roda_direita,
    ):
        pygame.draw.rect(
            tela,
            COR_RODA,
            roda,
            border_radius=4,
        )

        for indice in range(3):
            linha_y = (
                roda.top
                + 5
                + indice * max(
                    5,
                    roda.height // 4,
                )
            )

            pygame.draw.line(
                tela,
                COR_RODA_DETALHE,
                (
                    roda.left + 1,
                    linha_y,
                ),
                (
                    roda.right - 1,
                    linha_y,
                ),
                1,
            )

    # Corpo principal.
    corpo = pygame.Rect(
        int(x - largura / 2),
        int(y - altura / 2),
        largura,
        altura,
    )

    pygame.draw.rect(
        tela,
        COR_DRONE_CONTORNO,
        corpo.inflate(6, 6),
        border_radius=14,
    )

    pygame.draw.rect(
        tela,
        COR_DRONE_CORPO,
        corpo,
        border_radius=12,
    )

    # Placa superior.
    placa_superior = pygame.Rect(
        corpo.x + 6,
        corpo.y + 5,
        corpo.width - 12,
        corpo.height // 2,
    )

    pygame.draw.rect(
        tela,
        COR_DRONE_CORPO_CLARO,
        placa_superior,
        border_radius=9,
    )

    pygame.draw.line(
        tela,
        (214, 130, 23),
        (
            corpo.x + 8,
            corpo.centery + 2,
        ),
        (
            corpo.right - 8,
            corpo.centery + 2,
        ),
        2,
    )

    # Sensor frontal.
    direcao_x = math.cos(angulo)
    direcao_y = math.sin(angulo)

    sensor_x = (
        x
        + direcao_x * largura * 0.37
    )

    sensor_y = (
        y
        + direcao_y * altura * 0.37
    )

    pygame.draw.circle(
        tela,
        COR_SENSOR,
        (
            int(sensor_x),
            int(sensor_y),
        ),
        max(5, int(6 * escala)),
    )

    pygame.draw.circle(
        tela,
        COR_SENSOR_BRILHO,
        (
            int(sensor_x - 1),
            int(sensor_y - 1),
        ),
        max(2, int(2 * escala)),
    )

    # Feixe do sensor, discreto.
    feixe_final_x = (
        sensor_x
        + direcao_x * 22 * escala
    )

    feixe_final_y = (
        sensor_y
        + direcao_y * 22 * escala
    )

    superficie_feixe = pygame.Surface(
        tela.get_size(),
        pygame.SRCALPHA,
    )

    pygame.draw.line(
        superficie_feixe,
        (*COR_SENSOR, 75),
        (
            int(sensor_x),
            int(sensor_y),
        ),
        (
            int(feixe_final_x),
            int(feixe_final_y),
        ),
        max(2, int(3 * escala)),
    )

    tela.blit(
        superficie_feixe,
        (0, 0),
    )

    # Luz de estado pulsante.
    cor_luz = cor_luz_por_estado(
        estado
    )

    pulsacao = (
        0.65
        + 0.35 * (
            1 + math.sin(
                tempo_ms * 0.008
            )
        ) / 2
    )

    raio_luz = max(
        4,
        int(
            6
            * escala
            * pulsacao
        ),
    )

    luz_x = (
        x
        - direcao_x * 3
    )

    luz_y = (
        y
        - direcao_y * 3
    )

    pygame.draw.circle(
        tela,
        cor_luz,
        (
            int(luz_x),
            int(luz_y),
        ),
        raio_luz,
    )

    pygame.draw.circle(
        tela,
        COR_DRONE_CONTORNO,
        (
            int(luz_x),
            int(luz_y),
        ),
        raio_luz,
        1,
    )

    # Seta de orientação.
    ponta = (
        x + direcao_x * 34 * escala,
        y + direcao_y * 34 * escala,
    )

    perpendicular_x = -direcao_y
    perpendicular_y = direcao_x

    base_seta_x = (
        x + direcao_x * 23 * escala
    )

    base_seta_y = (
        y + direcao_y * 23 * escala
    )

    pontos_seta = [
        (
            int(ponta[0]),
            int(ponta[1]),
        ),
        (
            int(
                base_seta_x
                + perpendicular_x * 6 * escala
            ),
            int(
                base_seta_y
                + perpendicular_y * 6 * escala
            ),
        ),
        (
            int(
                base_seta_x
                - perpendicular_x * 6 * escala
            ),
            int(
                base_seta_y
                - perpendicular_y * 6 * escala
            ),
        ),
    ]

    pygame.draw.polygon(
        tela,
        COR_DRONE_CONTORNO,
        pontos_seta,
    )


# ============================================================
# VITIMA HUMANIZADA
# ============================================================

def desenhar_vitima_humanizada(
    tela,
    x,
    y,
    estado=VITIMA_AGUARDANDO,
    tempo_ms=0,
    escala=1.0,
    angulo=0.25,
):
    if estado == VITIMA_ATENDIDA:
        cor_marcador = COR_VITIMA_ATENDIDA
    elif estado == VITIMA_LOCALIZADA:
        cor_marcador = COR_VITIMA_LOCALIZADA
    else:
        cor_marcador = COR_VITIMA_AGUARDANDO

    superficie_pulso = pygame.Surface(
        tela.get_size(),
        pygame.SRCALPHA,
    )

    pulsacao = (
        22
        + int(
            5 * (
                1
                + math.sin(
                    tempo_ms * 0.006
                )
            )
        )
    )

    pygame.draw.circle(
        superficie_pulso,
        (*cor_marcador, 35),
        (
            int(x),
            int(y),
        ),
        int(
            (pulsacao + 11)
            * escala
        ),
    )

    pygame.draw.circle(
        superficie_pulso,
        (*cor_marcador, 105),
        (
            int(x),
            int(y),
        ),
        int(
            pulsacao * escala
        ),
        max(
            2,
            int(3 * escala),
        ),
    )

    tela.blit(
        superficie_pulso,
        (0, 0),
    )

    # Sombra da pessoa.
    sombra = pygame.Surface(
        (
            int(70 * escala),
            int(70 * escala),
        ),
        pygame.SRCALPHA,
    )

    pygame.draw.ellipse(
        sombra,
        COR_SOMBRA,
        pygame.Rect(
            int(12 * escala),
            int(25 * escala),
            int(46 * escala),
            int(22 * escala),
        ),
    )

    tela.blit(
        sombra,
        (
            int(x - 35 * escala),
            int(y - 35 * escala),
        ),
    )

    # Pessoa vista de cima, deitada levemente na diagonal.
    comprimento_tronco = 24 * escala
    largura_tronco = 14 * escala

    direcao_x = math.cos(angulo)
    direcao_y = math.sin(angulo)

    perpendicular_x = -direcao_y
    perpendicular_y = direcao_x

    cabeca_x = (
        x
        - direcao_x * 18 * escala
    )

    cabeca_y = (
        y
        - direcao_y * 18 * escala
    )

    quadril_x = (
        x
        + direcao_x * 10 * escala
    )

    quadril_y = (
        y
        + direcao_y * 10 * escala
    )

    # Cabeça.
    pygame.draw.circle(
        tela,
        COR_CABELO,
        (
            int(cabeca_x),
            int(cabeca_y),
        ),
        max(
            7,
            int(9 * escala),
        ),
    )

    pygame.draw.circle(
        tela,
        COR_PELE,
        (
            int(
                cabeca_x
                + direcao_x * 2 * escala
            ),
            int(
                cabeca_y
                + direcao_y * 2 * escala
            ),
        ),
        max(
            5,
            int(7 * escala),
        ),
    )

    # Tronco.
    pontos_tronco = [
        (
            int(
                x
                - direcao_x
                * comprimento_tronco / 2
                + perpendicular_x
                * largura_tronco / 2
            ),
            int(
                y
                - direcao_y
                * comprimento_tronco / 2
                + perpendicular_y
                * largura_tronco / 2
            ),
        ),
        (
            int(
                x
                - direcao_x
                * comprimento_tronco / 2
                - perpendicular_x
                * largura_tronco / 2
            ),
            int(
                y
                - direcao_y
                * comprimento_tronco / 2
                - perpendicular_y
                * largura_tronco / 2
            ),
        ),
        (
            int(
                x
                + direcao_x
                * comprimento_tronco / 2
                - perpendicular_x
                * largura_tronco / 2
            ),
            int(
                y
                + direcao_y
                * comprimento_tronco / 2
                - perpendicular_y
                * largura_tronco / 2
            ),
        ),
        (
            int(
                x
                + direcao_x
                * comprimento_tronco / 2
                + perpendicular_x
                * largura_tronco / 2
            ),
            int(
                y
                + direcao_y
                * comprimento_tronco / 2
                + perpendicular_y
                * largura_tronco / 2
            ),
        ),
    ]

    pygame.draw.polygon(
        tela,
        COR_ROUPA,
        pontos_tronco,
    )

    pygame.draw.line(
        tela,
        COR_ROUPA_CLARA,
        pontos_tronco[0],
        pontos_tronco[3],
        max(
            2,
            int(3 * escala),
        ),
    )

    # Braços.
    centro_braco_x = (
        x
        - direcao_x * 4 * escala
    )

    centro_braco_y = (
        y
        - direcao_y * 4 * escala
    )

    for lado in (-1, 1):
        inicio_x = (
            centro_braco_x
            + perpendicular_x
            * lado
            * 6
            * escala
        )

        inicio_y = (
            centro_braco_y
            + perpendicular_y
            * lado
            * 6
            * escala
        )

        final_x = (
            inicio_x
            + perpendicular_x
            * lado
            * 13
            * escala
            + direcao_x
            * 5
            * escala
        )

        final_y = (
            inicio_y
            + perpendicular_y
            * lado
            * 13
            * escala
            + direcao_y
            * 5
            * escala
        )

        pygame.draw.line(
            tela,
            COR_PELE,
            (
                int(inicio_x),
                int(inicio_y),
            ),
            (
                int(final_x),
                int(final_y),
            ),
            max(
                4,
                int(6 * escala),
            ),
        )

        pygame.draw.circle(
            tela,
            COR_PELE,
            (
                int(final_x),
                int(final_y),
            ),
            max(
                3,
                int(4 * escala),
            ),
        )

    # Pernas.
    for lado in (-1, 1):
        inicio_x = (
            quadril_x
            + perpendicular_x
            * lado
            * 4
            * escala
        )

        inicio_y = (
            quadril_y
            + perpendicular_y
            * lado
            * 4
            * escala
        )

        joelho_x = (
            inicio_x
            + direcao_x * 13 * escala
            + perpendicular_x
            * lado
            * 3
            * escala
        )

        joelho_y = (
            inicio_y
            + direcao_y * 13 * escala
            + perpendicular_y
            * lado
            * 3
            * escala
        )

        pe_x = (
            joelho_x
            + direcao_x * 12 * escala
        )

        pe_y = (
            joelho_y
            + direcao_y * 12 * escala
        )

        pygame.draw.line(
            tela,
            COR_CALCA,
            (
                int(inicio_x),
                int(inicio_y),
            ),
            (
                int(joelho_x),
                int(joelho_y),
            ),
            max(
                5,
                int(7 * escala),
            ),
        )

        pygame.draw.line(
            tela,
            COR_CALCA,
            (
                int(joelho_x),
                int(joelho_y),
            ),
            (
                int(pe_x),
                int(pe_y),
            ),
            max(
                5,
                int(7 * escala),
            ),
        )

        pygame.draw.circle(
            tela,
            COR_TENIS,
            (
                int(pe_x),
                int(pe_y),
            ),
            max(
                3,
                int(5 * escala),
            ),
        )

    # Símbolo de resgate.
    if estado in {
        VITIMA_LOCALIZADA,
        VITIMA_ATENDIDA,
    }:
        simbolo_x = int(
            x + 28 * escala
        )

        simbolo_y = int(
            y - 25 * escala
        )

        pygame.draw.circle(
            tela,
            cor_marcador,
            (
                simbolo_x,
                simbolo_y,
            ),
            max(
                9,
                int(11 * escala),
            ),
        )

        espessura = max(
            2,
            int(3 * escala),
        )

        pygame.draw.line(
            tela,
            COR_CRUZ,
            (
                simbolo_x - 5,
                simbolo_y,
            ),
            (
                simbolo_x + 5,
                simbolo_y,
            ),
            espessura,
        )

        pygame.draw.line(
            tela,
            COR_CRUZ,
            (
                simbolo_x,
                simbolo_y - 5,
            ),
            (
                simbolo_x,
                simbolo_y + 5,
            ),
            espessura,
        )