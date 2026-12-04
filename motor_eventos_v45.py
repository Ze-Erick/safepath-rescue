from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from random import Random
from time import monotonic
from typing import Any, Callable, Iterable, Optional

Posicao = tuple[int, int]

class CategoriaEvento(str, Enum):
    AMBIENTAL = "ambiental"
    ESTRUTURAL = "estrutural"
    HUMANO = "humano"
    TECNICO = "tecnico"

class TipoEvento(str, Enum):
    CRIAR_FOGO = "criar_fogo"
    AUMENTAR_FUMACA = "aumentar_fumaca"
    CRIAR_ESCOMBRO = "criar_escombro"
    BLOQUEAR_PORTA = "bloquear_porta"
    LIBERAR_PORTA = "liberar_porta"
    TOMBAMENTO_MOVEL = "tombamento_movel"
    NOVA_VITIMA = "nova_vitima"
    BATERIA_BAIXA = "bateria_baixa"

class OrigemComando(str, Enum):
    SISTEMA = "sistema"
    TECLADO = "teclado"
    MOUSE = "mouse"
    CONTROLE_PS4 = "controle_ps4"
    CAMERA = "camera"
    VOZ = "voz"
    ARDUINO = "arduino"

class EstadoEvento(str, Enum):
    PENDENTE = "pendente"
    REJEITADO = "rejeitado"
    EXECUTADO = "executado"
    EXPIRADO = "expirado"
    DESFEITO = "desfeito"

@dataclass(frozen=True)
class DefinicaoEvento:
    tipo: TipoEvento
    nome: str
    categoria: CategoriaEvento
    peso: int
    intensidade_padrao: int = 1
    duracao_padrao: Optional[float] = None
    recalcular: bool = True
    reversivel: bool = True
    exige_posicao: bool = True
    maximo_simultaneo: int = 1
    mensagem: str = ""

@dataclass
class ComandoEvento:
    tipo: TipoEvento
    origem: OrigemComando
    posicao: Optional[Posicao] = None
    intensidade: int = 1
    duracao: Optional[float] = None
    instante_solicitacao: float = field(default_factory=monotonic)
    metadados: dict[str, Any] = field(default_factory=dict)

@dataclass
class RegistroEvento:
    identificador: int
    comando: ComandoEvento
    definicao: DefinicaoEvento
    estado: EstadoEvento
    instante_inicio: float
    instante_fim: Optional[float] = None
    motivo: str = ""
    dados_reversao: dict[str, Any] = field(default_factory=dict)

    @property
    def ativo(self) -> bool:
        return self.estado == EstadoEvento.EXECUTADO

@dataclass
class ResultadoAplicacao:
    aceito: bool
    mensagem: str
    dados_reversao: dict[str, Any] = field(default_factory=dict)
    posicao_final: Optional[Posicao] = None

class CatalogoEventos:
    def __init__(self):
        self._definicoes = {
            TipoEvento.CRIAR_FOGO: DefinicaoEvento(TipoEvento.CRIAR_FOGO, "Criar foco de incendio", CategoriaEvento.AMBIENTAL, 20, 2, None, True, True, True, 3, "Novo foco de incendio detectado."),
            TipoEvento.AUMENTAR_FUMACA: DefinicaoEvento(TipoEvento.AUMENTAR_FUMACA, "Aumentar fumaca", CategoriaEvento.AMBIENTAL, 25, 2, 14.0, True, True, True, 4, "Concentracao de fumaca aumentou."),
            TipoEvento.CRIAR_ESCOMBRO: DefinicaoEvento(TipoEvento.CRIAR_ESCOMBRO, "Criar escombro", CategoriaEvento.ESTRUTURAL, 18, 1, None, True, True, True, 3, "Escombro bloqueou uma passagem."),
            TipoEvento.BLOQUEAR_PORTA: DefinicaoEvento(TipoEvento.BLOQUEAR_PORTA, "Bloquear porta", CategoriaEvento.ESTRUTURAL, 12, 1, None, True, True, True, 2, "Uma porta ficou indisponivel."),
            TipoEvento.LIBERAR_PORTA: DefinicaoEvento(TipoEvento.LIBERAR_PORTA, "Liberar porta", CategoriaEvento.ESTRUTURAL, 8, 1, None, True, True, True, 4, "Uma passagem foi liberada."),
            TipoEvento.TOMBAMENTO_MOVEL: DefinicaoEvento(TipoEvento.TOMBAMENTO_MOVEL, "Tombamento de movel", CategoriaEvento.ESTRUTURAL, 15, 1, None, True, True, True, 2, "Movel tombou sobre a rota."),
            TipoEvento.NOVA_VITIMA: DefinicaoEvento(TipoEvento.NOVA_VITIMA, "Nova vitima", CategoriaEvento.HUMANO, 4, 1, None, True, True, True, 2, "Novo pedido de socorro detectado."),
            TipoEvento.BATERIA_BAIXA: DefinicaoEvento(TipoEvento.BATERIA_BAIXA, "Bateria baixa", CategoriaEvento.TECNICO, 6, 1, 18.0, False, True, False, 1, "Bateria em estado de atencao."),
        }

    def obter(self, tipo: TipoEvento) -> DefinicaoEvento:
        return self._definicoes[tipo]

    def listar(self) -> list[DefinicaoEvento]:
        return list(self._definicoes.values())

    def sortear(self, randomizador: Random, tipos_permitidos: Optional[Iterable[TipoEvento]] = None) -> DefinicaoEvento:
        definicoes = self.listar()
        if tipos_permitidos is not None:
            permitidos = set(tipos_permitidos)
            definicoes = [d for d in definicoes if d.tipo in permitidos]
        if not definicoes:
            raise RuntimeError("Nenhum evento disponivel.")
        return randomizador.choices(definicoes, weights=[max(0, d.peso) for d in definicoes], k=1)[0]

AplicadorEvento = Callable[[ComandoEvento, DefinicaoEvento], ResultadoAplicacao]
ReversorEvento = Callable[[RegistroEvento], bool]

class MotorEventos:
    def __init__(self, aplicador: AplicadorEvento, reversor: Optional[ReversorEvento] = None, semente: int = 4501, catalogo: Optional[CatalogoEventos] = None, limite_historico: int = 100, relogio: Callable[[], float] = monotonic):
        self.catalogo = catalogo or CatalogoEventos()
        self.aplicador = aplicador
        self.reversor = reversor
        self.relogio = relogio
        self.semente = int(semente)
        self.randomizador = Random(self.semente)
        self.limite_historico = max(10, int(limite_historico))
        self.fila: list[ComandoEvento] = []
        self.ativos: list[RegistroEvento] = []
        self.historico: list[RegistroEvento] = []
        self.proximo_identificador = 1
        self.pausado = False
        self.eventos_automaticos = False
        self.intervalo_minimo = 6.0
        self.intervalo_maximo = 12.0
        self.proximo_sorteio = self._sortear_intervalo()
        self.tempo_acumulado = 0.0

    def _sortear_intervalo(self) -> float:
        return self.randomizador.uniform(self.intervalo_minimo, self.intervalo_maximo)

    def enfileirar(self, comando: ComandoEvento) -> None:
        self.fila.append(comando)

    def enfileirar_rapido(self, tipo: TipoEvento, origem: OrigemComando, posicao: Optional[Posicao] = None, intensidade: Optional[int] = None, duracao: Optional[float] = None, metadados: Optional[dict[str, Any]] = None) -> ComandoEvento:
        d = self.catalogo.obter(tipo)
        c = ComandoEvento(tipo, origem, posicao, intensidade if intensidade is not None else d.intensidade_padrao, duracao if duracao is not None else d.duracao_padrao, metadados=dict(metadados or {}))
        self.enfileirar(c)
        return c

    def sortear_comando(self, origem: OrigemComando, posicoes_candidatas: Iterable[Posicao], tipos_permitidos: Optional[Iterable[TipoEvento]] = None) -> ComandoEvento:
        d = self.catalogo.sortear(self.randomizador, tipos_permitidos)
        posicao = None
        if d.exige_posicao:
            candidatas = list(posicoes_candidatas)
            if not candidatas:
                raise RuntimeError("Evento sorteado exige posicao.")
            posicao = self.randomizador.choice(candidatas)
        return ComandoEvento(d.tipo, origem, posicao, d.intensidade_padrao, d.duracao_padrao, metadados={"semente": self.semente, "automatico": True})

    def contar_ativos(self, tipo: TipoEvento) -> int:
        return sum(1 for r in self.ativos if r.comando.tipo == tipo and r.ativo)

    def _registrar(self, registro: RegistroEvento) -> None:
        self.historico.append(registro)
        if len(self.historico) > self.limite_historico:
            del self.historico[:len(self.historico)-self.limite_historico]

    def executar_proximo(self) -> Optional[RegistroEvento]:
        if self.pausado or not self.fila:
            return None
        comando = self.fila.pop(0)
        d = self.catalogo.obter(comando.tipo)
        identificador = self.proximo_identificador
        self.proximo_identificador += 1
        instante = self.relogio()
        if self.contar_ativos(comando.tipo) >= d.maximo_simultaneo:
            r = RegistroEvento(identificador, comando, d, EstadoEvento.REJEITADO, instante, instante, "Limite simultaneo atingido.")
            self._registrar(r)
            return r
        if d.exige_posicao and comando.posicao is None:
            r = RegistroEvento(identificador, comando, d, EstadoEvento.REJEITADO, instante, instante, "Evento exige posicao alvo.")
            self._registrar(r)
            return r
        resultado = self.aplicador(comando, d)
        if not resultado.aceito:
            r = RegistroEvento(identificador, comando, d, EstadoEvento.REJEITADO, instante, instante, resultado.mensagem, resultado.dados_reversao)
            self._registrar(r)
            return r
        if resultado.posicao_final is not None:
            comando.posicao = resultado.posicao_final
        r = RegistroEvento(identificador, comando, d, EstadoEvento.EXECUTADO, instante, motivo=resultado.mensagem, dados_reversao=resultado.dados_reversao)
        self.ativos.append(r)
        self._registrar(r)
        return r

    def atualizar(self, delta_tempo: float, posicoes_candidatas: Optional[Iterable[Posicao]] = None) -> list[RegistroEvento]:
        if delta_tempo < 0:
            raise ValueError("delta_tempo nao pode ser negativo.")
        executados = []
        if not self.pausado:
            self.tempo_acumulado += delta_tempo
            if self.eventos_automaticos and self.tempo_acumulado >= self.proximo_sorteio:
                self.enfileirar(self.sortear_comando(OrigemComando.SISTEMA, list(posicoes_candidatas or [])))
                self.tempo_acumulado = 0.0
                self.proximo_sorteio = self._sortear_intervalo()
        while self.fila and not self.pausado:
            r = self.executar_proximo()
            if r is not None:
                executados.append(r)
        self._expirar_eventos()
        return executados

    def _expirar_eventos(self) -> None:
        agora = self.relogio()
        for r in list(self.ativos):
            duracao = r.comando.duracao
            if duracao is None or not r.ativo or agora - r.instante_inicio < duracao:
                continue
            if r.definicao.reversivel and self.reversor is not None:
                self.reversor(r)
            r.estado = EstadoEvento.EXPIRADO
            r.instante_fim = agora
            self.ativos.remove(r)

    def desfazer_ultimo(self) -> Optional[RegistroEvento]:
        if self.reversor is None:
            return None
        for r in reversed(self.ativos):
            if r.definicao.reversivel and r.ativo and self.reversor(r):
                r.estado = EstadoEvento.DESFEITO
                r.instante_fim = self.relogio()
                self.ativos.remove(r)
                return r
        return None

    def alternar_automaticos(self) -> bool:
        self.eventos_automaticos = not self.eventos_automaticos
        self.tempo_acumulado = 0.0
        self.proximo_sorteio = self._sortear_intervalo()
        return self.eventos_automaticos

    def pausar(self, valor: bool = True) -> None:
        self.pausado = bool(valor)

    def resumo(self) -> dict[str, Any]:
        return {"semente": self.semente, "pausado": self.pausado, "automaticos": self.eventos_automaticos, "fila": len(self.fila), "ativos": len(self.ativos), "historico": len(self.historico), "proximo_sorteio": round(self.proximo_sorteio, 2)}
