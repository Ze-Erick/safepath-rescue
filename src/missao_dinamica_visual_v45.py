from __future__ import annotations

from collections import deque
from copy import deepcopy
from math import sin, cos, pi, atan2
import pygame

from cenario_laboratorio_v45 import (
    BASE, VITIMA, LINHAS, COLUNAS, PORTAS_DINAMICAS,
    MOVEIS_TOMBAVEIS, NOMES_COMODOS, criar_mapa_laboratorio_v45,
)
from diretor_sinistro_causal_v45 import DiretorSinistroCausalV45 as DiretorContextualV45
from exibicao_responsiva_v45 import ExibicaoResponsiva
from estado_dinamico_fases_v45 import EstadoDinamicoMissao2V45 as EstadoDinamicoResidencia
from estado_dinamico_residencia_v45 import ResultadoRotas
from motor_eventos_v45 import MotorEventos, OrigemComando, TipoEvento
from visual_profissional_v45 import desenhar_casa_profissional, desenhar_personagens, desenhar_efeitos
from painel_premium_v45 import desenhar_painel_premium

LARGURA, ALTURA, FPS = 1600, 900, 60
CELL = 42
MAP_X, MAP_Y = 42, 94
PANEL_X, PANEL_W = 1010, 550
BOTAO_REINICIAR = pygame.Rect(PANEL_X+20, 742, 240, 46)

C = {
    "bg": (8, 13, 18), "panel": (19, 28, 37), "panel2": (28, 40, 51),
    "wall": (44, 52, 60), "line": (70, 84, 96), "text": (232, 239, 243),
    "muted": (155, 171, 183), "green": (69, 221, 151), "blue": (61, 153, 229),
    "amber": (239, 180, 64), "red": (235, 83, 70), "purple": (142, 91, 217),
}

FLOORS = [(39,51,61),(45,54,64),(48,51,61),(44,58,59),(52,48,44),(38,52,65),(45,48,54),(50,53,58),(42,47,52),(35,49,58)]


def bfs(mapa, inicio, destino):
    bloqueios={1,6,7,8,9,10}; q=deque([inicio]); pais={inicio:None}
    while q:
        atual=q.popleft()
        if atual==destino:
            rota=[]
            while atual is not None:
                rota.append(atual); atual=pais[atual]
            return list(reversed(rota))
        l,c=atual
        for p in ((l-1,c),(l+1,c),(l,c-1),(l,c+1)):
            if 0<=p[0]<len(mapa) and 0<=p[1]<len(mapa[0]) and p not in pais and mapa[p[0]][p[1]] not in bloqueios:
                pais[p]=atual; q.append(p)
    return []


def planejar(mapa, atual, vitima, base):
    ida=bfs(mapa,atual,vitima); retorno=bfs(mapa,vitima,base)
    if not ida: return ResultadoRotas(False,motivo="sem rota ate a vitima")
    if not retorno: return ResultadoRotas(False,motivo="sem rota de retorno")
    return ResultadoRotas(True,ida,retorno)


def centro(p): return (MAP_X+p[1]*CELL+CELL//2, MAP_Y+p[0]*CELL+CELL//2)

def aproximar(valor, alvo, passo):
    if valor < alvo: return min(alvo, valor + passo)
    if valor > alvo: return max(alvo, valor - passo)
    return valor

def celula_mouse(pos):
    if pos is None: return None
    c=(pos[0]-MAP_X)//CELL; l=(pos[1]-MAP_Y)//CELL
    return (int(l),int(c)) if 0<=l<LINHAS and 0<=c<COLUNAS else None


def desenhar_casa(tela, estado, fonte_peq):
    # floor zones
    for i,(nome,(l,c,h,w)) in enumerate(NOMES_COMODOS):
        x=MAP_X+c*CELL; y=MAP_Y+l*CELL
        pygame.draw.rect(tela,FLOORS[i%len(FLOORS)],(x,y,w*CELL,h*CELL),border_radius=4)
        label=fonte_peq.render(nome,True,(118,135,146))
        tela.blit(label,(x+8,y+6))
    # cells, walls and obstacles
    for l,row in enumerate(estado.mapa):
        for c,val in enumerate(row):
            x=MAP_X+c*CELL; y=MAP_Y+l*CELL; rect=pygame.Rect(x,y,CELL-1,CELL-1)
            if val==1:
                pygame.draw.rect(tela,(24,31,38),rect)
                pygame.draw.rect(tela,C["wall"],(x+4,y+4,CELL-9,CELL-9),border_radius=4)
            elif val==6:
                pygame.draw.rect(tela,(115,78,48),(x+6,y+8,CELL-13,CELL-17),border_radius=5)
                pygame.draw.line(tela,(171,126,79),(x+8,y+12),(x+CELL-9,y+CELL-12),3)
            elif val in {8,9,10}:
                color=C["red"] if val in {8,10} else (136,113,88)
                pygame.draw.rect(tela,color,(x+5,y+5,CELL-11,CELL-11),border_radius=7)
                if val==9:
                    pygame.draw.circle(tela,(190,166,126),(x+13,y+24),8)
                    pygame.draw.circle(tela,(86,74,63),(x+28,y+15),9)
            pygame.draw.rect(tela,(58,69,79),rect,1)
    # registered doors
    for p in PORTAS_DINAMICAS:
        x,y=centro(p)
        color=C["red"] if p in estado.portas_bloqueadas else C["amber"]
        pygame.draw.line(tela,color,(x-13,y+14),(x+13,y-12),5)
        pygame.draw.circle(tela,color,(x-13,y+14),4)


def desenhar_rota(tela, rota, cor, largura):
    if len(rota)>1:
        pygame.draw.lines(tela,cor,False,[centro(p) for p in rota],largura)
        for p in rota[::max(1,len(rota)//10)]: pygame.draw.circle(tela,cor,centro(p),3)


def desenhar_safepath(tela, p, analisando=False):
    x,y=centro(p)
    pygame.draw.ellipse(tela,(0,0,0,80),(x-22,y+13,44,13))
    pygame.draw.circle(tela,(32,48,58),(x-14,y+9),10); pygame.draw.circle(tela,(32,48,58),(x+14,y+9),10)
    pygame.draw.rect(tela,(224,176,47),(x-19,y-13,38,26),border_radius=9)
    pygame.draw.rect(tela,(255,214,77),(x-14,y-9,28,12),border_radius=6)
    pygame.draw.circle(tela,C["blue"],(x-8,y-3),4); pygame.draw.circle(tela,C["blue"],(x+8,y-3),4)
    pygame.draw.line(tela,(180,188,194),(x,y-13),(x,y-23),2); pygame.draw.circle(tela,C["red"] if analisando else C["green"],(x,y-25),4)


def criar_sessao_missao():
    estado = EstadoDinamicoResidencia(deepcopy(criar_mapa_laboratorio_v45()), BASE, VITIMA, planejar)
    motor = MotorEventos(estado.aplicar_evento, estado.reverter_evento, semente=4535)
    diretor = DiretorContextualV45(semente=4541, intervalo_minimo=1.8, intervalo_maximo=2.3, cooldown_recalculo=1.0)
    return estado, motor, diretor


def adicionar_historico(historico, mensagem):
    mensagem = str(mensagem).strip()
    if mensagem and (not historico or historico[-1] != mensagem):
        historico.append(mensagem)
        del historico[:-40]


def decisao_evento_valido(diretor, estado, rota, origem):
    permitidos = {TipoEvento.CRIAR_FOGO, TipoEvento.AUMENTAR_FUMACA, TipoEvento.CRIAR_ESCOMBRO}
    ultimo_erro = None
    for _ in range(12):
        try:
            decisao = diretor.escolher(estado, rota, origem)
            if decisao.comando.tipo in permitidos:
                return decisao
        except Exception as exc:
            ultimo_erro = exc
    if ultimo_erro:
        raise ultimo_erro
    raise RuntimeError("Nenhum evento contextual valido disponivel.")


def main():
    pygame.init()
    ex = ExibicaoResponsiva(LARGURA, ALTURA, "SafePath Rescue V4.5 - Casa de Sinistro Dinamica", True, (1400, 800))
    tela = ex.superficie
    clock = pygame.time.Clock()
    fonte = pygame.font.SysFont("segoeui", 17)
    small = pygame.font.SysFont("segoeui", 12)
    bold = pygame.font.SysFont("segoeui", 18, bold=True)
    title = pygame.font.SysFont("segoeui", 29, bold=True)

    estado, motor, diretor = criar_sessao_missao()
    selecionado = TipoEvento.CRIAR_FOGO
    alvo = None
    automatico = False
    historico = ["Sistema pronto. Aguardando inicio."]
    pos_robo = BASE
    pos_visual = [float(BASE[0]), float(BASE[1])]
    angulo_robo = -pi / 2
    rota_ativa = list(estado.rota_ida)
    indice_rota = 0
    tempo_mov = 0.0
    velocidade = 0.23
    pausado = True
    analisando = 0.0
    fase = "IDA"
    tempo_resgate = 0.0
    vitima_resgatada = False
    missao_iniciada = False
    tempo_missao = 0.0
    tempo_ida = 0.0
    tempo_retorno = 0.0
    eventos_aceitos = 0
    eventos_rejeitados = 0
    rota_anterior = []
    fade_rota = 0.0
    feedback_reinicio = 0.0
    bloqueio_reinicio = 0.0
    cooldown_espera = 0.0
    mapeamento = {
        pygame.K_F1: TipoEvento.CRIAR_FOGO,
        pygame.K_F2: TipoEvento.AUMENTAR_FUMACA,
        pygame.K_F3: TipoEvento.CRIAR_ESCOMBRO,
    }

    executando = True
    while executando:
        dt = clock.tick(FPS) / 1000.0
        diretor.atualizar_tempo(0.0 if pausado else dt)
        analisando = max(0, analisando - dt)
        fade_rota = max(0, fade_rota - dt)
        feedback_reinicio = max(0, feedback_reinicio - dt)
        bloqueio_reinicio = max(0, bloqueio_reinicio - dt)
        cooldown_espera = max(0, cooldown_espera - dt)
        solicitar_reinicio = False
        mouse = ex.converter_mouse()
        alvo = celula_mouse(mouse)

        if fase not in {"CONCLUIDA"} and not pausado:
            tempo_missao += dt
            if fase in {"IDA", "RESGATE"}: tempo_ida += dt
            elif fase == "RETORNO": tempo_retorno += dt

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                executando = False
                continue
            if ex.processar_evento(ev):
                continue
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    executando = False
                elif ev.key == pygame.K_r and bloqueio_reinicio <= 0:
                    solicitar_reinicio = True
                elif ev.key == pygame.K_SPACE and fase != "CONCLUIDA":
                    if not missao_iniciada:
                        missao_iniciada = True
                        pausado = False
                        adicionar_historico(historico, "Missao iniciada pelo operador.")
                    else:
                        pausado = not pausado
                    adicionar_historico(historico, "Operacao pausada." if pausado else "Operacao retomada.")
                elif ev.key in mapeamento:
                    selecionado = mapeamento[ev.key]
                elif ev.key == pygame.K_F8 and fase != "CONCLUIDA":
                    try:
                        dec = decisao_evento_valido(diretor, estado, rota_ativa, OrigemComando.TECLADO)
                        motor.enfileirar(dec.comando)
                        adicionar_historico(historico, "F8: " + dec.justificativa)
                    except Exception as exc:
                        adicionar_historico(historico, "F8 rejeitado: " + str(exc))
                elif ev.key == pygame.K_F9 and fase != "CONCLUIDA":
                    automatico = not automatico
                    diretor.tempo_desde_evento = 999
                    adicionar_historico(historico, "Diretor automatico: " + ("ATIVO" if automatico else "PAUSADO"))
                elif ev.key == pygame.K_F10:
                    r = motor.desfazer_ultimo()
                    if r:
                        rota_ativa = bfs(estado.mapa, pos_robo, VITIMA if fase in {"IDA", "RESGATE"} else BASE)
                        indice_rota = 0
                    adicionar_historico(historico, "Ultimo evento desfeito." if r else "Nada para desfazer.")
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and mouse is not None:
                if BOTAO_REINICIAR.collidepoint(mouse) and bloqueio_reinicio <= 0:
                    solicitar_reinicio = True
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 3 and alvo and fase != "CONCLUIDA":
                motor.enfileirar_rapido(selecionado, OrigemComando.MOUSE, alvo, 3 if selecionado == TipoEvento.CRIAR_FOGO else 2)
                adicionar_historico(historico, f"Operador solicitou {selecionado.value} em {alvo}.")

        if solicitar_reinicio:
            estado, motor, diretor = criar_sessao_missao()
            selecionado = TipoEvento.CRIAR_FOGO
            alvo = None
            automatico = False
            historico = ["Missao reiniciada. Sistema pronto para nova execucao."]
            pos_robo = BASE
            pos_visual = [float(BASE[0]), float(BASE[1])]
            angulo_robo = -pi / 2
            rota_ativa = list(estado.rota_ida)
            indice_rota = 0
            tempo_mov = 0.0
            pausado = True
            analisando = 0.0
            fase = "IDA"
            tempo_resgate = 0.0
            vitima_resgatada = False
            missao_iniciada = False
            tempo_missao = tempo_ida = tempo_retorno = 0.0
            eventos_aceitos = eventos_rejeitados = 0
            rota_anterior = []
            fade_rota = 0.0
            feedback_reinicio = 1.6
            bloqueio_reinicio = 0.45
            cooldown_espera = 0.0

        if automatico and fase != "CONCLUIDA" and diretor.pronto():
            try:
                dec = decisao_evento_valido(diretor, estado, rota_ativa, OrigemComando.SISTEMA)
                motor.enfileirar(dec.comando)
                adicionar_historico(historico, dec.justificativa)
                diretor.tempo_desde_evento = 0
            except Exception as exc:
                if cooldown_espera <= 0:
                    adicionar_historico(historico, "Diretor aguardou: " + str(exc))
                    cooldown_espera = 6.0
                diretor.tempo_desde_evento = 0

        estado.definir_fase(fase)
        motor.pausar(pausado or fase == "CONCLUIDA")
        antes = list(rota_ativa)
        registros = motor.atualizar(dt, estado.posicoes_candidatas())
        if registros:
            for r in registros:
                aceito = r.estado.value == "executado"
                if aceito: eventos_aceitos += 1
                else: eventos_rejeitados += 1
                if automatico:
                    fake = type("D", (), {"comando": r.comando, "justificativa": "Evento contextual automatico.", "alvo_na_rota": r.comando.posicao in antes, "indice_rota": 0})()
                    diretor.registrar_aplicacao(fake, aceito, r.motivo)
                adicionar_historico(historico, f"{r.comando.tipo.value}: {r.estado.value} - {r.motivo}")
            nova_rota = bfs(estado.mapa, pos_robo, VITIMA if fase in {"IDA", "RESGATE"} else BASE)
            if nova_rota and nova_rota != rota_ativa:
                rota_anterior = rota_ativa
                rota_ativa = nova_rota
                fade_rota = 1.4
                analisando = 0.55
                indice_rota = 0

        if fase == "RESGATE" and not pausado:
            tempo_resgate -= dt
            if tempo_resgate <= 0:
                vitima_resgatada = True
                fase = "RETORNO"
                rota_ativa = bfs(estado.mapa, pos_robo, BASE)
                indice_rota = 0
                adicionar_historico(historico, "Vitima estabilizada. Retorno a base iniciado.")

        if fase in {"IDA", "RETORNO"} and not pausado and analisando <= 0 and rota_ativa:
            tempo_mov += dt
            if tempo_mov >= velocidade:
                tempo_mov = 0
                indice_rota = min(indice_rota + 1, len(rota_ativa) - 1)
                anterior_robo = pos_robo
                pos_robo = rota_ativa[indice_rota]
                if pos_robo != anterior_robo:
                    angulo_robo = atan2(pos_robo[0] - anterior_robo[0], pos_robo[1] - anterior_robo[1])
                estado.definir_robo(pos_robo)
                if fase == "IDA" and pos_robo == VITIMA:
                    fase = "RESGATE"
                    tempo_resgate = 1.5
                    adicionar_historico(historico, "Vitima localizada. Estabilizacao em andamento.")
                elif fase == "RETORNO" and pos_robo == BASE:
                    fase = "CONCLUIDA"
                    automatico = False
                    pausado = False
                    adicionar_historico(historico, "Missao concluida. Vitima entregue na base.")

        # Interpolacao visual: a logica permanece em celulas, mas o modelo desliza entre elas.
        velocidade_visual = 5.8 * dt
        pos_visual[0] = aproximar(pos_visual[0], float(pos_robo[0]), velocidade_visual)
        pos_visual[1] = aproximar(pos_visual[1], float(pos_robo[1]), velocidade_visual)
        def centro_suave(p):
            if p == pos_robo:
                return (MAP_X + pos_visual[1] * CELL + CELL // 2, MAP_Y + pos_visual[0] * CELL + CELL // 2)
            return centro(p)

        tela.fill(C["bg"])
        tela.blit(title.render("MISSÃO 2  •  CASA DE SINISTRO DINÂMICA", True, C["text"]), (42, 34))
        tela.blit(fonte.render("Fogo, fumaça e escombros • resgate completo e replanejamento contínuo", True, C["muted"]), (44, 68))
        desenhar_casa_profissional(tela, estado, NOMES_COMODOS, MAP_X, MAP_Y, CELL, small)
        if fade_rota > 0:
            desenhar_rota(tela, rota_anterior, C["red"], 7)
        desenhar_rota(tela, rota_ativa, C["green"], 6)
        tempo_ms = pygame.time.get_ticks()
        desenhar_efeitos(tela, estado.ambiente, MAP_X, MAP_Y, CELL, tempo_ms)
        desenhar_personagens(tela, centro_suave, pos_robo, VITIMA, fase, vitima_resgatada, angulo_robo, tempo_ms, analisando > 0, pausado)
        if alvo:
            x = MAP_X + alvo[1] * CELL
            y = MAP_Y + alvo[0] * CELL
            pygame.draw.rect(tela, C["amber"], (x, y, CELL - 1, CELL - 1), 3, border_radius=4)

        desenhar_painel_premium(
            tela, PANEL_X, PANEL_W, estado, motor, diretor, fase, pausado,
            analisando, automatico, tempo_missao, tempo_ida, tempo_retorno,
            eventos_aceitos, eventos_rejeitados, rota_ativa, indice_rota,
            historico, selecionado, BOTAO_REINICIAR, fonte, small, bold,
        )
        pygame.draw.rect(tela, (14, 22, 29), (42, 812, 1518, 52), border_radius=10)
        rodape = "R reiniciar  |  F1 fogo  |  F2 fumaca  |  F3 escombro  |  F8 evento na rota  |  F9 automatico  |  F10 desfazer"
        tela.blit(fonte.render(rodape, True, C["text"]), (64, 829))
        ex.apresentar()

    pygame.quit()


if __name__ == "__main__":
    main()
