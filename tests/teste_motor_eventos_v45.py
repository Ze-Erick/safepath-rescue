from copy import deepcopy
from motor_eventos_v45 import CatalogoEventos, EstadoEvento, MotorEventos, OrigemComando, ResultadoAplicacao, TipoEvento
LIVRE, PAREDE, ESCOMBRO = 0, 1, 9
MAPA_BASE = [[1,1,1,1,1],[1,0,0,0,1],[1,0,0,0,1],[1,0,0,0,1],[1,1,1,1,1]]
class RelogioTeste:
    def __init__(self): self.tempo=100.0
    def agora(self): return self.tempo
    def avancar(self,s): self.tempo+=s
class MundoTeste:
    def __init__(self): self.mapa=deepcopy(MAPA_BASE); self.fogo={}; self.fumaca={}; self.protegidas={(1,1),(3,3)}
    def aplicar(self,c,d):
        p=c.posicao
        if p is not None and p in self.protegidas: return ResultadoAplicacao(False,"Posicao protegida.")
        if c.tipo==TipoEvento.CRIAR_FOGO:
            a=self.fogo.get(p,0); self.fogo[p]=max(a,c.intensidade); return ResultadoAplicacao(True,d.mensagem,{"tipo":"fogo","posicao":p,"valor_anterior":a})
        if c.tipo==TipoEvento.AUMENTAR_FUMACA:
            a=self.fumaca.get(p,0); self.fumaca[p]=min(100,a+c.intensidade*15); return ResultadoAplicacao(True,d.mensagem,{"tipo":"fumaca","posicao":p,"valor_anterior":a})
        if c.tipo in {TipoEvento.CRIAR_ESCOMBRO,TipoEvento.TOMBAMENTO_MOVEL}:
            l,col=p; a=self.mapa[l][col]
            if a!=LIVRE: return ResultadoAplicacao(False,"A celula nao esta livre.")
            self.mapa[l][col]=ESCOMBRO; return ResultadoAplicacao(True,d.mensagem,{"tipo":"mapa","posicao":p,"valor_anterior":a})
        if c.tipo==TipoEvento.BATERIA_BAIXA: return ResultadoAplicacao(True,d.mensagem,{"tipo":"bateria"})
        return ResultadoAplicacao(False,"Evento nao suportado.")
    def reverter(self,r):
        d=r.dados_reversao; t=d.get("tipo"); p=d.get("posicao")
        if t=="fogo":
            if d["valor_anterior"]==0: self.fogo.pop(p,None)
            else: self.fogo[p]=d["valor_anterior"]
            return True
        if t=="fumaca":
            if d["valor_anterior"]==0: self.fumaca.pop(p,None)
            else: self.fumaca[p]=d["valor_anterior"]
            return True
        if t=="mapa": self.mapa[p[0]][p[1]]=d["valor_anterior"]; return True
        return t=="bateria"
def main():
    mundo=MundoTeste(); relogio=RelogioTeste(); motor=MotorEventos(mundo.aplicar,mundo.reverter,23011,CatalogoEventos(),relogio=relogio.agora)
    motor.enfileirar_rapido(TipoEvento.CRIAR_FOGO,OrigemComando.TECLADO,(2,2),3)
    motor.enfileirar_rapido(TipoEvento.AUMENTAR_FUMACA,OrigemComando.MOUSE,(2,3),2,5.0)
    motor.enfileirar_rapido(TipoEvento.CRIAR_ESCOMBRO,OrigemComando.TECLADO,(3,2))
    motor.enfileirar_rapido(TipoEvento.CRIAR_FOGO,OrigemComando.TECLADO,(1,1))
    resultados=motor.atualizar(0.016)
    print("=== MOTOR DE EVENTOS V4.5 ===")
    for r in resultados: print(r.identificador,r.comando.tipo.value,r.estado.value,r.comando.posicao,r.motivo)
    assert [r.estado for r in resultados]==[EstadoEvento.EXECUTADO,EstadoEvento.EXECUTADO,EstadoEvento.EXECUTADO,EstadoEvento.REJEITADO]
    assert mundo.fogo[(2,2)]==3 and mundo.fumaca[(2,3)]==30 and mundo.mapa[3][2]==ESCOMBRO
    ultimo=motor.desfazer_ultimo(); assert ultimo and ultimo.estado==EstadoEvento.DESFEITO and mundo.mapa[3][2]==LIVRE
    relogio.avancar(6); motor.atualizar(0.016); assert (2,3) not in mundo.fumaca
    candidatas=[(1,2),(1,3),(2,1),(2,2),(2,3),(3,1),(3,2)]
    c=motor.sortear_comando(OrigemComando.SISTEMA,candidatas,{TipoEvento.CRIAR_FOGO,TipoEvento.AUMENTAR_FUMACA,TipoEvento.CRIAR_ESCOMBRO})
    print("\nEVENTO SORTEADO:",c.tipo.value,c.posicao,c.metadados)
    print("\nRESUMO:",motor.resumo())
    assert c.posicao in candidatas and c.metadados["semente"]==23011 and len(motor.historico)==4
    print("\nMOTOR DE EVENTOS V4.5 VALIDADO COM SUCESSO.")
if __name__=="__main__": main()
