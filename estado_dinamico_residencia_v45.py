from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Callable, Iterable, Optional

from motor_eventos_v45 import (
    ComandoEvento,
    DefinicaoEvento,
    RegistroEvento,
    ResultadoAplicacao,
    TipoEvento,
)

Posicao = tuple[int, int]
LIVRE = 0
PAREDE = 1
MOVEL = 6
JANELA_FECHADA = 7
PORTA_BLOQUEADA = 8
ESCOMBRO = 9
BLOQUEIO_AMBIENTAL = 10
BLOQUEIOS = {PAREDE, MOVEL, JANELA_FECHADA, PORTA_BLOQUEADA, ESCOMBRO, BLOQUEIO_AMBIENTAL}

@dataclass
class EstadoAmbiente:
    fumaca: int = 0
    temperatura: int = 20
    fogo: int = 0

@dataclass
class ResultadoRotas:
    valida: bool
    rota_ida: list[Posicao] = field(default_factory=list)
    rota_retorno: list[Posicao] = field(default_factory=list)
    motivo: str = ""

PlanejadorRotas = Callable[[list[list[int]], Posicao, Posicao, Posicao], ResultadoRotas]

class EstadoDinamicoResidencia:
    def __init__(self, mapa_base: list[list[int]], base: Posicao, vitima: Posicao, planejador: PlanejadorRotas):
        if not mapa_base or not mapa_base[0]:
            raise ValueError("Mapa vazio.")
        largura = len(mapa_base[0])
        if any(len(linha) != largura for linha in mapa_base):
            raise ValueError("Mapa nao retangular.")
        self.mapa_base = deepcopy(mapa_base)
        self.mapa = deepcopy(mapa_base)
        self.base = base
        self.vitima = vitima
        self.posicao_robo = base
        self.planejador = planejador
        self.ambiente: dict[Posicao, EstadoAmbiente] = {}
        self.portas_bloqueadas: set[Posicao] = set()
        self.vitimas_adicionais: set[Posicao] = set()
        self.bateria_percentual = 100
        self.rota_ida: list[Posicao] = []
        self.rota_retorno: list[Posicao] = []
        self.recalculos = 0
        self.ultima_mensagem = "Estado dinamico inicializado."
        self._atualizar_rotas_iniciais()

    @property
    def altura(self) -> int:
        return len(self.mapa)

    @property
    def largura(self) -> int:
        return len(self.mapa[0])

    @property
    def protegidas(self) -> set[Posicao]:
        return {self.base, self.vitima, self.posicao_robo}

    def dentro(self, posicao: Posicao) -> bool:
        l, c = posicao
        return 0 <= l < self.altura and 0 <= c < self.largura

    def valor(self, posicao: Posicao) -> int:
        return self.mapa[posicao[0]][posicao[1]]

    def definir_robo(self, posicao: Posicao) -> None:
        if not self.dentro(posicao):
            raise ValueError("Posicao do robo fora do mapa.")
        self.posicao_robo = posicao

    def _atualizar_rotas_iniciais(self) -> None:
        resultado = self.planejador(self.mapa, self.posicao_robo, self.vitima, self.base)
        if not resultado.valida:
            raise RuntimeError(f"Mapa inicial sem rotas validas: {resultado.motivo}")
        self.rota_ida = resultado.rota_ida
        self.rota_retorno = resultado.rota_retorno

    def posicoes_candidatas(self) -> list[Posicao]:
        candidatas = []
        for l in range(self.altura):
            for c in range(self.largura):
                p = (l, c)
                if p not in self.protegidas and self.valor(p) == LIVRE:
                    candidatas.append(p)
        return candidatas

    def _ambiente(self, posicao: Posicao) -> EstadoAmbiente:
        if posicao not in self.ambiente:
            self.ambiente[posicao] = EstadoAmbiente()
        return self.ambiente[posicao]

    def _simular_mapa(self, posicao: Posicao, valor: int) -> ResultadoRotas:
        copia = deepcopy(self.mapa)
        copia[posicao[0]][posicao[1]] = valor
        return self.planejador(copia, self.posicao_robo, self.vitima, self.base)

    def _aceitar_bloqueio(self, comando: ComandoEvento, definicao: DefinicaoEvento, valor: int) -> ResultadoAplicacao:
        posicao = comando.posicao
        assert posicao is not None
        if not self.dentro(posicao):
            return ResultadoAplicacao(False, "Posicao fora do mapa.")
        if posicao in self.protegidas:
            return ResultadoAplicacao(False, "Posicao protegida.")
        anterior = self.valor(posicao)
        if anterior != LIVRE:
            return ResultadoAplicacao(False, "A celula nao esta livre.")
        rotas = self._simular_mapa(posicao, valor)
        if not rotas.valida:
            return ResultadoAplicacao(False, f"Evento rejeitado: {rotas.motivo}")
        self.mapa[posicao[0]][posicao[1]] = valor
        self.rota_ida = rotas.rota_ida
        self.rota_retorno = rotas.rota_retorno
        self.recalculos += 1
        self.ultima_mensagem = definicao.mensagem
        return ResultadoAplicacao(True, definicao.mensagem, {
            "tipo": "mapa", "posicao": posicao, "valor_anterior": anterior,
            "rota_ida_anterior": [], "rota_retorno_anterior": []
        })

    def aplicar_evento(self, comando: ComandoEvento, definicao: DefinicaoEvento) -> ResultadoAplicacao:
        posicao = comando.posicao
        if definicao.exige_posicao and posicao is None:
            return ResultadoAplicacao(False, "Evento exige posicao.")
        if posicao is not None and not self.dentro(posicao):
            return ResultadoAplicacao(False, "Posicao fora do mapa.")
        if comando.tipo == TipoEvento.CRIAR_ESCOMBRO:
            return self._aceitar_bloqueio(comando, definicao, ESCOMBRO)
        if comando.tipo == TipoEvento.TOMBAMENTO_MOVEL:
            return self._aceitar_bloqueio(comando, definicao, MOVEL)
        if comando.tipo == TipoEvento.BLOQUEAR_PORTA:
            resultado = self._aceitar_bloqueio(comando, definicao, PORTA_BLOQUEADA)
            if resultado.aceito:
                self.portas_bloqueadas.add(posicao)
            return resultado
        if comando.tipo == TipoEvento.LIBERAR_PORTA:
            assert posicao is not None
            anterior = self.valor(posicao)
            if anterior not in {PORTA_BLOQUEADA, ESCOMBRO, MOVEL}:
                return ResultadoAplicacao(False, "Nao existe bloqueio liberavel nesta celula.")
            self.mapa[posicao[0]][posicao[1]] = LIVRE
            rotas = self.planejador(self.mapa, self.posicao_robo, self.vitima, self.base)
            if not rotas.valida:
                self.mapa[posicao[0]][posicao[1]] = anterior
                return ResultadoAplicacao(False, "Liberacao produziu estado inconsistente.")
            self.portas_bloqueadas.discard(posicao)
            self.rota_ida, self.rota_retorno = rotas.rota_ida, rotas.rota_retorno
            self.recalculos += 1
            return ResultadoAplicacao(True, definicao.mensagem, {"tipo":"mapa","posicao":posicao,"valor_anterior":anterior})
        if comando.tipo == TipoEvento.CRIAR_FOGO:
            assert posicao is not None
            if posicao in self.protegidas:
                return ResultadoAplicacao(False, "Posicao protegida.")
            amb = self._ambiente(posicao)
            anterior = (amb.fogo, amb.temperatura, amb.fumaca, self.valor(posicao))
            amb.fogo = max(amb.fogo, comando.intensidade)
            amb.temperatura = min(120, amb.temperatura + 25 * comando.intensidade)
            amb.fumaca = min(100, amb.fumaca + 15 * comando.intensidade)
            valor_novo = BLOQUEIO_AMBIENTAL if amb.temperatura >= 75 or amb.fumaca >= 75 else self.valor(posicao)
            rotas = self._simular_mapa(posicao, valor_novo) if valor_novo != self.valor(posicao) else self.planejador(self.mapa, self.posicao_robo, self.vitima, self.base)
            if not rotas.valida:
                amb.fogo, amb.temperatura, amb.fumaca, _ = anterior
                return ResultadoAplicacao(False, f"Fogo rejeitado: {rotas.motivo}")
            if valor_novo != self.valor(posicao):
                self.mapa[posicao[0]][posicao[1]] = valor_novo
            self.rota_ida, self.rota_retorno = rotas.rota_ida, rotas.rota_retorno
            self.recalculos += 1
            return ResultadoAplicacao(True, definicao.mensagem, {"tipo":"ambiente","posicao":posicao,"anterior":anterior})
        if comando.tipo == TipoEvento.AUMENTAR_FUMACA:
            assert posicao is not None
            if posicao in self.protegidas:
                return ResultadoAplicacao(False, "Posicao protegida.")
            amb = self._ambiente(posicao)
            anterior = (amb.fogo, amb.temperatura, amb.fumaca, self.valor(posicao))
            amb.fumaca = min(100, amb.fumaca + 15 * comando.intensidade)
            valor_novo = BLOQUEIO_AMBIENTAL if amb.fumaca >= 75 else self.valor(posicao)
            rotas = self._simular_mapa(posicao, valor_novo) if valor_novo != self.valor(posicao) else self.planejador(self.mapa, self.posicao_robo, self.vitima, self.base)
            if not rotas.valida:
                amb.fogo, amb.temperatura, amb.fumaca, _ = anterior
                return ResultadoAplicacao(False, f"Fumaca rejeitada: {rotas.motivo}")
            if valor_novo != self.valor(posicao):
                self.mapa[posicao[0]][posicao[1]] = valor_novo
            self.rota_ida, self.rota_retorno = rotas.rota_ida, rotas.rota_retorno
            self.recalculos += 1
            return ResultadoAplicacao(True, definicao.mensagem, {"tipo":"ambiente","posicao":posicao,"anterior":anterior})
        if comando.tipo == TipoEvento.NOVA_VITIMA:
            assert posicao is not None
            if self.valor(posicao) != LIVRE:
                return ResultadoAplicacao(False, "Nova vitima exige celula livre.")
            self.vitimas_adicionais.add(posicao)
            return ResultadoAplicacao(True, definicao.mensagem, {"tipo":"vitima","posicao":posicao})
        if comando.tipo == TipoEvento.BATERIA_BAIXA:
            anterior = self.bateria_percentual
            self.bateria_percentual = max(10, self.bateria_percentual - 35 * comando.intensidade)
            return ResultadoAplicacao(True, definicao.mensagem, {"tipo":"bateria","valor_anterior":anterior})
        return ResultadoAplicacao(False, "Evento ainda nao implementado no estado dinamico.")

    def reverter_evento(self, registro: RegistroEvento) -> bool:
        dados = registro.dados_reversao
        tipo = dados.get("tipo")
        if tipo == "mapa":
            p = dados["posicao"]
            self.mapa[p[0]][p[1]] = dados["valor_anterior"]
            self.portas_bloqueadas.discard(p)
        elif tipo == "ambiente":
            p = dados["posicao"]
            f, t, fum, valor = dados["anterior"]
            amb = self._ambiente(p)
            amb.fogo, amb.temperatura, amb.fumaca = f, t, fum
            self.mapa[p[0]][p[1]] = valor
        elif tipo == "vitima":
            self.vitimas_adicionais.discard(dados["posicao"])
        elif tipo == "bateria":
            self.bateria_percentual = dados["valor_anterior"]
        else:
            return False
        rotas = self.planejador(self.mapa, self.posicao_robo, self.vitima, self.base)
        if not rotas.valida:
            return False
        self.rota_ida, self.rota_retorno = rotas.rota_ida, rotas.rota_retorno
        self.recalculos += 1
        self.ultima_mensagem = "Ultimo evento desfeito."
        return True

    def resumo(self) -> dict:
        return {
            "dimensoes": (self.altura, self.largura),
            "recalculos": self.recalculos,
            "focos_fogo": sum(1 for a in self.ambiente.values() if a.fogo > 0),
            "celulas_fumaca": sum(1 for a in self.ambiente.values() if a.fumaca > 0),
            "portas_bloqueadas": len(self.portas_bloqueadas),
            "vitimas_adicionais": len(self.vitimas_adicionais),
            "bateria": self.bateria_percentual,
            "rota_ida": len(self.rota_ida),
            "rota_retorno": len(self.rota_retorno),
            "mensagem": self.ultima_mensagem,
        }
