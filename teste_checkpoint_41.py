from copy import deepcopy
from collections import deque
from cenario_laboratorio_v45 import criar_mapa_laboratorio_v45,BASE,VITIMA
from estado_dinamico_fases_v45 import EstadoDinamicoMissao2V45
from estado_dinamico_residencia_v45 import ResultadoRotas
from diretor_sinistro_causal_v45 import DiretorSinistroCausalV45
from motor_eventos_v45 import MotorEventos,OrigemComando,TipoEvento

def bfs(m,i,d):
 q=deque([i]);pais={i:None};bloq={1,6,7,8,9,10}
 while q:
  a=q.popleft()
  if a==d:
   r=[]
   while a is not None:r.append(a);a=pais[a]
   return list(reversed(r))
  l,c=a
  for p in ((l-1,c),(l+1,c),(l,c-1),(l,c+1)):
   if 0<=p[0]<len(m) and 0<=p[1]<len(m[0]) and p not in pais and m[p[0]][p[1]] not in bloq:pais[p]=a;q.append(p)
 return []
def planejar(m,a,v,b):
 ida=bfs(m,a,v);ret=bfs(m,v,b);return ResultadoRotas(bool(ida and ret),ida,ret,'' if ida and ret else 'rota indisponivel')
def main():
 e=EstadoDinamicoMissao2V45(deepcopy(criar_mapa_laboratorio_v45()),BASE,VITIMA,planejar);d=DiretorSinistroCausalV45();m=MotorEventos(e.aplicar_evento,e.reverter_evento,semente=4541)
 tipos=[]
 for _ in range(8):
  dec=d.escolher(e,e.rota_ida,OrigemComando.SISTEMA);tipos.append(dec.comando.tipo);m.enfileirar(dec.comando);r=m.atualizar(.01)[0];d.registrar_aplicacao(dec,r.estado.value=='executado',r.motivo)
  if len(m.ativos)>4:m.desfazer_ultimo()
 assert set(tipos)<={TipoEvento.CRIAR_FOGO,TipoEvento.AUMENTAR_FUMACA,TipoEvento.CRIAR_ESCOMBRO}
 assert 1.8<=d.intervalo_minimo<=d.intervalo_maximo<=2.3 and d.cooldown_recalculo==1.0
 e.definir_fase('RETORNO'); e.definir_robo(VITIMA); dec=d.escolher(e,e.rota_retorno,OrigemComando.SISTEMA); m.enfileirar(dec.comando); m.atualizar(.01)
 e.definir_fase('CONCLUIDA'); m.enfileirar_rapido(TipoEvento.CRIAR_ESCOMBRO,OrigemComando.SISTEMA,(5,5)); rr=m.atualizar(.01)[0]; assert rr.estado.value=='rejeitado'
 print('CHECKPOINT 41 - TESTES CAUSAIS APROVADOS')
if __name__=='__main__':main()
