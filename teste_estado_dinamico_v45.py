from collections import deque
from copy import deepcopy
from estado_dinamico_residencia_v45 import EstadoDinamicoResidencia, ResultadoRotas, LIVRE, PAREDE, ESCOMBRO
from motor_eventos_v45 import MotorEventos, OrigemComando, TipoEvento, EstadoEvento

def bfs(mapa, inicio, destino):
    bloqueios={1,6,7,8,9,10}; fila=deque([inicio]); pais={inicio:None}
    while fila:
        atual=fila.popleft()
        if atual==destino:
            rota=[]
            while atual is not None: rota.append(atual); atual=pais[atual]
            return list(reversed(rota))
        l,c=atual
        for p in ((l-1,c),(l+1,c),(l,c-1),(l,c+1)):
            if 0<=p[0]<len(mapa) and 0<=p[1]<len(mapa[0]) and p not in pais and mapa[p[0]][p[1]] not in bloqueios:
                pais[p]=atual; fila.append(p)
    return []

def planejar(mapa, atual, vitima, base):
    ida=bfs(mapa,atual,vitima); retorno=bfs(mapa,vitima,base)
    if not ida: return ResultadoRotas(False,motivo="sem rota ate a vitima")
    if not retorno: return ResultadoRotas(False,motivo="sem rota de retorno")
    return ResultadoRotas(True,ida,retorno)

MAPA=[
[1,1,1,1,1,1,1,1,1],
[1,0,0,0,1,0,0,0,1],
[1,0,1,0,1,0,1,0,1],
[1,0,1,0,0,0,1,0,1],
[1,0,1,1,1,0,1,0,1],
[1,0,0,0,0,0,0,0,1],
[1,1,1,1,1,1,1,1,1],]

def main():
    estado=EstadoDinamicoResidencia(deepcopy(MAPA),(5,1),(1,7),planejar)
    motor=MotorEventos(estado.aplicar_evento,estado.reverter_evento,semente=4510)
    inicial=len(estado.rota_ida)
    motor.enfileirar_rapido(TipoEvento.CRIAR_ESCOMBRO,OrigemComando.MOUSE,(5,3))
    r1=motor.atualizar(0.016)[0]
    assert r1.estado==EstadoEvento.EXECUTADO and estado.mapa[5][3]==ESCOMBRO and len(estado.rota_ida)!=inicial
    motor.enfileirar_rapido(TipoEvento.CRIAR_ESCOMBRO,OrigemComando.MOUSE,(3,4))
    r2=motor.atualizar(0.016)[0]
    assert r2.estado==EstadoEvento.REJEITADO and estado.mapa[3][4]==LIVRE
    motor.enfileirar_rapido(TipoEvento.CRIAR_FOGO,OrigemComando.TECLADO,(1,5),3)
    r3=motor.atualizar(0.016)[0]
    assert r3.estado==EstadoEvento.EXECUTADO and estado.ambiente[(1,5)].fogo==3
    motor.enfileirar_rapido(TipoEvento.AUMENTAR_FUMACA,OrigemComando.TECLADO,(3,5),2)
    r4=motor.atualizar(0.016)[0]
    assert r4.estado==EstadoEvento.EXECUTADO and estado.ambiente[(3,5)].fumaca==30
    motor.enfileirar_rapido(TipoEvento.CRIAR_FOGO,OrigemComando.TECLADO,(5,1),3)
    r5=motor.atualizar(0.016)[0]
    assert r5.estado==EstadoEvento.REJEITADO
    desfeito=motor.desfazer_ultimo(); assert desfeito is not None
    resumo=estado.resumo()
    print("=== ESTADO DINAMICO V4.5 ===")
    for r in [r1,r2,r3,r4,r5]: print(r.identificador,r.comando.tipo.value,r.estado.value,r.comando.posicao,r.motivo)
    print("RESUMO:",resumo)
    print("ESTADO DINAMICO DA RESIDENCIA V4.5 VALIDADO COM SUCESSO.")
if __name__=="__main__": main()
