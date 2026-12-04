from __future__ import annotations
from collections import deque
from dataclasses import dataclass
from random import Random
from typing import Optional
from motor_eventos_v45 import ComandoEvento, OrigemComando, TipoEvento
from cenario_laboratorio_v45 import PORTAS_DINAMICAS, MOVEIS_TOMBAVEIS, ZONAS_INCENDIO

Posicao=tuple[int,int]

@dataclass
class DecisaoContextual:
    comando: ComandoEvento
    justificativa: str
    alvo_na_rota: bool
    indice_rota: int

class DiretorContextualV45:
    def __init__(self,semente=4535,intervalo_minimo=3.0,intervalo_maximo=6.0,cooldown_recalculo=2.5):
        self.semente=int(semente); self.rng=Random(self.semente)
        self.intervalo_minimo=float(intervalo_minimo); self.intervalo_maximo=float(intervalo_maximo)
        self.cooldown_recalculo=float(cooldown_recalculo); self.tempo_desde_evento=999.0
        self.proximo_evento=self._intervalo(); self.historico=[]
    def _intervalo(self): return self.rng.uniform(self.intervalo_minimo,self.intervalo_maximo)
    def atualizar_tempo(self,dt): self.tempo_desde_evento+=max(0.0,dt)
    def pronto(self): return self.tempo_desde_evento>=self.proximo_evento and self.tempo_desde_evento>=self.cooldown_recalculo
    def registrar_aplicacao(self,decisao,aceito,motivo):
        self.historico.append({"tipo":decisao.comando.tipo.value,"posicao":decisao.comando.posicao,"aceito":aceito,"justificativa":decisao.justificativa,"motivo":motivo})
        self.tempo_desde_evento=0.0; self.proximo_evento=self._intervalo()
    def _candidatas_rota(self,rota,protegidas):
        if len(rota)<7: return []
        inicio=max(2,int(len(rota)*0.25)); fim=min(len(rota)-2,int(len(rota)*0.80)+1)
        return [(i,rota[i]) for i in range(inicio,fim) if rota[i] not in protegidas]
    def _vizinhos(self,p,altura,largura):
        l,c=p
        return [(a,b) for a,b in ((l-1,c),(l+1,c),(l,c-1),(l,c+1)) if 0<=a<altura and 0<=b<largura]
    def escolher(self,estado,rota_ativa,origem=OrigemComando.SISTEMA):
        protegidas=estado.protegidas
        candidatas=self._candidatas_rota(rota_ativa,protegidas)
        if not candidatas: raise RuntimeError("Rota curta demais para evento contextual.")
        # 65% diretamente na rota; 25% adjacente; 10% zona plausivel.
        faixa=self.rng.random()
        if faixa<0.65:
            indice,alvo=self.rng.choice(candidatas); alvo_na_rota=True
            possiveis=[TipoEvento.CRIAR_ESCOMBRO,TipoEvento.AUMENTAR_FUMACA]
            # fogo direto apenas se a celula estiver em zona plausivel
            if any(alvo in zona for zona in ZONAS_INCENDIO.values()): possiveis.append(TipoEvento.CRIAR_FOGO)
            tipo=self.rng.choice(possiveis)
            justificativa="Evento selecionado diretamente na rota ativa para exigir decisao rapida."
        elif faixa<0.90:
            indice,pivo=self.rng.choice(candidatas); alvo_na_rota=False
            viz=[p for p in self._vizinhos(pivo,estado.altura,estado.largura) if p not in protegidas and estado.valor(p)==0]
            alvo=self.rng.choice(viz) if viz else pivo
            tipo=self.rng.choice([TipoEvento.AUMENTAR_FUMACA,TipoEvento.CRIAR_FOGO,TipoEvento.CRIAR_ESCOMBRO])
            justificativa="Evento surgiu ao lado da rota e ameaca o corredor de passagem."
        else:
            # seleciona somente portas que realmente existem e estejam proximas da rota
            portas=[p for p in PORTAS_DINAMICAS if p not in protegidas and min(abs(p[0]-r[0])+abs(p[1]-r[1]) for r in rota_ativa)<=2]
            if portas:
                alvo=self.rng.choice(portas); tipo=TipoEvento.BLOQUEAR_PORTA; indice=min(range(len(rota_ativa)),key=lambda i:abs(rota_ativa[i][0]-alvo[0])+abs(rota_ativa[i][1]-alvo[1])); alvo_na_rota=alvo in rota_ativa
                justificativa="Uma porta existente proxima da rota foi bloqueada pelo sinistro."
            else:
                indice,alvo=self.rng.choice(candidatas); tipo=TipoEvento.AUMENTAR_FUMACA; alvo_na_rota=True
                justificativa="Fumaca se acumulou no corredor ativo."
        intensidade=3 if tipo==TipoEvento.CRIAR_FOGO else 2
        return DecisaoContextual(ComandoEvento(tipo,origem,alvo,intensidade,metadados={"contextual":True,"semente":self.semente}),justificativa,alvo_na_rota,indice)

    def escolher_movimento_tombado(self,estado,rota_ativa,origem=OrigemComando.SISTEMA)->Optional[DecisaoContextual]:
        candidatos=[]
        for movel,destinos in MOVEIS_TOMBAVEIS.items():
            for destino in destinos:
                if destino in rota_ativa and destino not in estado.protegidas and estado.dentro(destino) and estado.valor(destino)==0:
                    candidatos.append((movel,destino,rota_ativa.index(destino)))
        if not candidatos: return None
        movel,destino,indice=self.rng.choice(candidatos)
        cmd=ComandoEvento(TipoEvento.TOMBAMENTO_MOVEL,origem,destino,1,metadados={"movel_origem":movel,"contextual":True})
        return DecisaoContextual(cmd,"Movel existente tombou sobre a rota ativa.",True,indice)
