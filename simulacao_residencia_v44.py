import math
import sys

import pygame

from exibicao_responsiva_v44 import (
    ExibicaoResponsiva,
)

import preview_residencia_v43 as visual

from cenario_residencia_v43 import (
    BASE_POSICAO,
    VITIMA_POSICAO,
    executar_validacao_v43,
)

from efeitos_domesticos_v3 import (
    desenhar_fumaca,
    desenhar_incendio,
    desenhar_ondas_calor,
    desenhar_rota_luminosa,
    desenhar_zona_risco,
)

from missao_residencia_v43 import (
    FASE_ACOPLANDO,
    FASE_AGUARDANDO,
    FASE_ATENDENDO,
    FASE_CONCLUIDA,
    FASE_ERRO,
    FASE_IDA,
    FASE_LOCALIZANDO,
    FASE_PLANEJANDO,
    FASE_TRANSPORTANDO,
    ControladorMissaoV43,
)

from painel_domestico_v3 import (
    desenhar_painel_premium,
)

from personagens_v3 import (
    ESTADO_AGUARDANDO,
    ESTADO_ATENDIMENTO,
    ESTADO_CONCLUIDA,
    ESTADO_CRITICO,
    ESTADO_MOVIMENTO,
    VITIMA_AGUARDANDO,
    VITIMA_ATENDIDA,
    VITIMA_LOCALIZADA,
    desenhar_drone_safepath,
    desenhar_vitima_humanizada,
)

from riscos_residencia_v43 import (
    AMBIENTE_V43,
    obter_condicoes_v43,
    obter_risco_v43,
)

from planejamento_ambiental_v43 import (
    obter_criticas_da_rota,
    recalcular_rota_ambiental,
    rota_contem_risco_critico,
)

from cenario_residencia_v43 import (
    criar_mapa_padrao_v43,
)

from transporte_resgate_v43 import (
    desenhar_modulo_transportando_vitima,
)


# ============================================================
# CONFIGURACAO
# ============================================================

LARGURA = visual.LARGURA
ALTURA = visual.ALTURA
FPS = visual.FPS

COR_FUNDO = visual.COR_FUNDO

MODO_MISSAO = "Missao Padrao Animada"


# ============================================================
# CONVERSAO DE POSICOES
# ============================================================

def converter_celula(posicao):
    return visual.centro_celula(
        posicao
    )


# ============================================================
# ESTADOS VISUAIS
# ============================================================

def obter_estado_drone(
    controlador,
):
    if controlador.fase == FASE_CONCLUIDA:
        return ESTADO_CONCLUIDA

    if controlador.fase in {
        FASE_LOCALIZANDO,
        FASE_ATENDENDO,
        FASE_ACOPLANDO,
    }:
        return ESTADO_ATENDIMENTO

    if controlador.risco_atual > 75:
        return ESTADO_CRITICO

    if controlador.fase in {
        FASE_IDA,
        FASE_TRANSPORTANDO,
    }:
        return ESTADO_MOVIMENTO

    return ESTADO_AGUARDANDO


def obter_estado_vitima(
    controlador,
):
    if controlador.vitima_atendida:
        return VITIMA_ATENDIDA

    if controlador.vitima_localizada:
        return VITIMA_LOCALIZADA

    return VITIMA_AGUARDANDO


def obter_texto_vitima(
    controlador,
):
    if controlador.vitima_atendida:
        return "Atendida"

    if controlador.vitima_localizada:
        return "Localizada"

    return "Aguardando"


def obter_texto_retorno(
    controlador,
):
    if controlador.retornou_base:
        return "Concluido"

    if controlador.transportando:
        return "Transportando"

    return "Pendente"


# ============================================================
# DESENHO DO AMBIENTE
# ============================================================

def desenhar_residencia(
    tela,
    fonte_placa,
    fonte_tecnica,
    tempo,
    visao_tecnica,
    controlador,
):
    visual.desenhar_pisos(
        tela
    )

    visual.desenhar_exterior_premium_v43(
        tela=tela,
        fonte_placa=fonte_placa,
        tempo_ms=tempo,
        janela_aberta=False,
        modo_colapso=False,
        transporte_ativo=(
            controlador.modulo_acoplado
        ),
    )

    visual.desenhar_moveis_premium_v43(
        tela
    )

    visual.desenhar_tv_frontal_sala_v43(
        tela
    )

    visual.desenhar_paredes(
        tela
    )

    visual.desenhar_porta(
        tela,
        (5, 4),
        "horizontal",
    )

    visual.desenhar_porta(
        tela,
        (5, 9),
        "horizontal",
    )

    visual.desenhar_porta(
        tela,
        visual.PORTA_QUARTO,
        "horizontal",
    )

    visual.desenhar_porta(
        tela,
        (10, 11),
        "vertical",
    )

    visual.desenhar_porta(
        tela,
        visual.PORTA_LATERAL_GARAGEM,
        "vertical",
    )

    visual.desenhar_janela(
        tela,
        aberta=False,
    )

    visual.desenhar_placas(
        tela,
        fonte_placa,
    )

    if visao_tecnica:
        visual.desenhar_grade_tecnica(
            tela,
            fonte_tecnica,
        )


def desenhar_efeitos_ambientais_v43(
    tela,
    tempo,
):
    """
    Representa visualmente os mesmos valores ambientais
    utilizados pela Logica Fuzzy e pela velocidade adaptativa.
    """

    for posicao, condicoes in AMBIENTE_V43.items():
        fumaca = condicoes["fumaca"]
        temperatura = condicoes["temperatura"]
        risco = obter_risco_v43(
            posicao
        )

        # Zona colorida pulsante.
        desenhar_zona_risco(
            tela,
            posicao,
            visual.ORIGEM_X,
            visual.ORIGEM_Y,
            visual.TAMANHO,
            risco,
            tempo,
        )

        # Fumaca proporcional ao valor ambiental.
        if fumaca >= 18:
            desenhar_fumaca(
                tela,
                posicao,
                visual.ORIGEM_X,
                visual.ORIGEM_Y,
                visual.TAMANHO,
                fumaca,
                tempo,
            )

        # Ondas de calor aparecem nas regioes quentes.
        if temperatura >= 45:
            desenhar_ondas_calor(
                tela,
                posicao,
                visual.ORIGEM_X,
                visual.ORIGEM_Y,
                visual.TAMANHO,
                temperatura,
                tempo,
            )

        # Fogo visivel somente nas celulas mais criticas.
        if temperatura >= 80:
            desenhar_incendio(
                tela,
                posicao,
                visual.ORIGEM_X,
                visual.ORIGEM_Y,
                visual.TAMANHO,
                temperatura,
                tempo,
            )


# ============================================================
# DESENHO DA MISSAO
# ============================================================

def desenhar_missao(
    tela,
    controlador,
    tempo,
):
    if controlador.rota_ativa:
        desenhar_rota_luminosa(
            tela,
            controlador.rota_ativa,
            visual.ORIGEM_X,
            visual.ORIGEM_Y,
            visual.TAMANHO,
            tempo,
        )

    # Durante o transporte, desenha primeiro o módulo,
    # deixando o Drone SafePath visualmente à frente.
    if controlador.transportando:
        desenhar_modulo_transportando_vitima(
            tela,
            drone_x=controlador.x,
            drone_y=controlador.y,
            angulo=controlador.angulo,
            tempo_ms=tempo,
            escala=0.78,
        )

    desenhar_drone_safepath(
        tela,
        x=controlador.x,
        y=controlador.y,
        angulo=controlador.angulo,
        estado=obter_estado_drone(
            controlador
        ),
        tempo_ms=tempo,
        escala=0.58,
    )

    # A vítima permanece no quarto até o módulo
    # ser acoplado. Depois passa a ser desenhada
    # sobre o módulo de transporte.
    if not controlador.modulo_acoplado:
        centro_vitima = visual.centro_celula(
            VITIMA_POSICAO
        )

        desenhar_vitima_humanizada(
            tela,
            x=centro_vitima[0],
            y=centro_vitima[1],
            estado=obter_estado_vitima(
                controlador
            ),
            tempo_ms=tempo,
            escala=0.56,
            angulo=0.25,
        )


# ============================================================
# DADOS DO PAINEL
# ============================================================

def criar_dados_painel(
    controlador,
):
    posicao = controlador.posicao_atual

    if posicao is None:
        posicao = BASE_POSICAO

    condicoes = obter_condicoes_v43(
        posicao
    )

    return {
        "modo": MODO_MISSAO,
        "estado": controlador.estado,
        "fase": controlador.fase,
        "fumaca": condicoes["fumaca"],
        "temperatura": condicoes[
            "temperatura"
        ],
        "risco": controlador.risco_atual,
        "velocidade": controlador.velocidade,
        "rota": len(
            controlador.rota_ativa
        ),
        "recalculos": controlador.recalculos,
        "progresso": controlador.progresso,
        "vitima": obter_texto_vitima(
            controlador
        ),
        "retorno": obter_texto_retorno(
            controlador
        ),
    }


def aplicar_replanejamento_ambiental(
    controlador,
):
    """
    Analisa a rota estrutural de ida e substitui
    simultaneamente as rotas de ida e retorno.

    O retorno utiliza a rota segura em ordem inversa,
    impedindo que o modulo com a vitima atravesse
    fumaca, calor ou fogo criticos.
    """

    rota_original_ida = list(
        controlador.rota_ida
    )

    rota_original_retorno = list(
        controlador.rota_retorno
    )

    ida_possui_risco = (
        rota_contem_risco_critico(
            rota_original_ida
        )
    )

    retorno_possui_risco = (
        rota_contem_risco_critico(
            rota_original_retorno
        )
    )

    if (
        not ida_possui_risco
        and not retorno_possui_risco
    ):
        controlador.estado = (
            "Rotas aprovadas pela varredura ambiental"
        )

        return False

    resultado = recalcular_rota_ambiental(
        mapa=criar_mapa_padrao_v43(),
        inicio=BASE_POSICAO,
        destino=VITIMA_POSICAO,
        posicoes_protegidas={
            BASE_POSICAO,
            VITIMA_POSICAO,
        },
    )

    rota_segura_ida = resultado[
        "caminho"
    ]

    if rota_segura_ida is None:
        controlador.estado = (
            "Nenhuma rota ambiental segura"
        )

        return False

    rota_segura_retorno = list(
        reversed(
            rota_segura_ida
        )
    )

    if rota_contem_risco_critico(
        rota_segura_retorno
    ):
        controlador.estado = (
            "Retorno seguro nao encontrado"
        )

        return False

    sucesso = (
        controlador.substituir_rotas_seguras(
            rota_ida_segura=rota_segura_ida,
            rota_retorno_segura=(
                rota_segura_retorno
            ),
            registrar_recalculo=True,
        )
    )

    return sucesso


def desenhar_rodape_missao_1(tela, area, fonte):
    """Rodape enxuto para apresentacao: somente controles realmente usados."""
    pygame.draw.rect(tela, (42, 48, 58), area, border_radius=12)
    pygame.draw.rect(tela, (91, 101, 115), area, 1, border_radius=12)
    controles = [
        ("V", "Visual"),
        ("ESPACO", "Executar"),
        ("R", "Reiniciar"),
        ("ESC", "Sair"),
    ]
    x = area.x + 14
    for tecla, acao in controles:
        tecla_renderizada = fonte.render(tecla, True, (24, 30, 28))
        tecla_area = pygame.Rect(x, area.centery - 14, tecla_renderizada.get_width() + 14, 28)
        pygame.draw.rect(tela, (53, 210, 123), tecla_area, border_radius=6)
        tela.blit(tecla_renderizada, tecla_renderizada.get_rect(center=tecla_area.center))
        acao_renderizada = fonte.render(acao, True, (174, 183, 194))
        tela.blit(acao_renderizada, (tecla_area.right + 6, area.centery - acao_renderizada.get_height() // 2))
        x = tecla_area.right + 6 + acao_renderizada.get_width() + 22

# ============================================================
# APLICACAO
# ============================================================

def main():
    pygame.init()

    exibicao = ExibicaoResponsiva(
        largura_logica=LARGURA,
        altura_logica=ALTURA,
        titulo="SafePath Rescue V4.4 - Missao Padrao",
        iniciar_tela_cheia=True,
        tamanho_janela=(
            LARGURA,
            ALTURA,
        ),
    )

    tela = exibicao.superficie


    relogio = pygame.time.Clock()

    fonte_placa = pygame.font.SysFont(
        "arial",
        9,
        bold=True,
    )

    fonte_tecnica = pygame.font.SysFont(
        "arial",
        7,
    )

    fontes_painel = {
        "logo": pygame.font.SysFont(
            "arial",
            24,
            bold=True,
        ),
        "subtitulo": pygame.font.SysFont(
            "arial",
            13,
        ),
        "titulo": pygame.font.SysFont(
            "arial",
            14,
            bold=True,
        ),
        "texto": pygame.font.SysFont(
            "arial",
            14,
        ),
        "pequena": pygame.font.SysFont(
            "arial",
            12,
        ),
    }

    dados_rotas = executar_validacao_v43()

    controlador = ControladorMissaoV43(
        rota_ida=dados_rotas[
            "rota_padrao"
        ],
        rota_retorno=dados_rotas[
            "retorno_padrao"
        ],
        converter_celula=(
            converter_celula
        ),
        obter_risco=obter_risco_v43,
    )

    visao_tecnica = False
    replanejamento_aplicado = False
    executando = True

    while executando:
        delta_tempo = (
            relogio.tick(FPS)
            / 1000.0
        )

        tempo = pygame.time.get_ticks()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                executando = False

            elif exibicao.processar_evento(
                evento
            ):
                continue

            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    executando = False

                elif (
                    evento.key == pygame.K_q
                    and evento.mod
                    & pygame.KMOD_CTRL
                ):
                    executando = False

                elif evento.key == pygame.K_SPACE:
                    controlador.iniciar()

                    replanejamento_aplicado = (
                        aplicar_replanejamento_ambiental(
                            controlador
                        )
                    )

                elif evento.key == pygame.K_r:
                    controlador.reiniciar()
                    replanejamento_aplicado = False

                elif evento.key == pygame.K_v:
                    visao_tecnica = (
                        not visao_tecnica
                    )

        controlador.atualizar(
            delta_tempo
        )

        tela.fill(
            COR_FUNDO
        )

        desenhar_residencia(
            tela=tela,
            fonte_placa=fonte_placa,
            fonte_tecnica=fonte_tecnica,
            tempo=tempo,
            visao_tecnica=visao_tecnica,
            controlador=controlador,
        )

        desenhar_efeitos_ambientais_v43(
            tela=tela,
            tempo=tempo,
        )

        desenhar_missao(
            tela=tela,
            controlador=controlador,
            tempo=tempo,
        )

        dados_painel = criar_dados_painel(
            controlador
        )

        desenhar_painel_premium(
            tela,
            visual.PAINEL,
            dados_painel,
            fontes_painel,
        )

        desenhar_rodape_missao_1(
            tela,
            visual.RODAPE,
            fontes_painel["pequena"],
        )

        exibicao.apresentar()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()