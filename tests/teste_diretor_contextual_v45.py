from collections import deque
from copy import deepcopy
from cenario_laboratorio_v45 import criar_mapa_laboratorio_v45,BASE,VITIMA,PORTAS_DINAMICAS
from diretor_contextual_v45 import DiretorContextualV45
from estado_dinamico_residencia_v45 import EstadoDinamicoResidencia,ResultadoRotas
from motor_eventos_v45 import MotorEventos,OrigemComando,TipoEvento

def bfs(mapa,i,d):
 bq={1,6,7,8,9,10}; q=deque([i]); pais={i:None}
 while q:
  a=q.popleft()
  if a==d:
   r=[]
   while a is not None:r.append(a);a=pais[a]
   return list(reversed(r))
  l,c=a
  for p in ((l-1,c),(l+1,c),(l,c-1),(l,c+1)):
   if 0<=p[0]<len(mapa) and 0<=p[1]<len(mapa[0]) and p not in pais and mapa[p[0]][p[1]] not in bq:pais[p]=a;q.append(p)
 return []
def planejar(m,a,v,b):
 ida=bfs(m,a,v);ret=bfs(m,v,b)
 return ResultadoRotas(bool(ida and ret),ida,ret,"" if ida and ret else "rota indisponivel")
def main():
 e=EstadoDinamicoResidencia(deepcopy(criar_mapa_laboratorio_v45()),BASE,VITIMA,planejar); m=MotorEventos(e.aplicar_evento,e.reverter_evento,semente=4535); d=DiretorContextualV45(semente=4535)
 aceitos=0; na_rota=0
 for _ in range(12):
  dec=d.escolher(e,e.rota_ida,OrigemComando.SISTEMA); m.enfileirar(dec.comando); r=m.atualizar(0.01)[0]; d.registrar_aplicacao(dec,r.estado.value=="executado",r.motivo)
  if r.estado.value=="executado":aceitos+=1
  if dec.alvo_na_rota:na_rota+=1
  if len(m.ativos)>5:m.desfazer_ultimo()
 assert len(PORTAS_DINAMICAS)==7 and na_rota>=6 and len(d.historico)==12 and aceitos>=1
 print("=== DIRETOR CONTEXTUAL V4.5 ===");print("Eventos:",len(d.historico),"Na rota:",na_rota,"Aceitos:",aceitos);print("Intervalo:",d.intervalo_minimo,d.intervalo_maximo,"Cooldown:",d.cooldown_recalculo)
 print("DIRETOR CONTEXTUAL V4.5 VALIDADO COM SUCESSO.")
if __name__=="__main__":main()
