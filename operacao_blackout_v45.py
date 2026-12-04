from __future__ import annotations
import math, random
import pygame
from exibicao_responsiva_v45 import ExibicaoResponsiva
from personagens_v3 import desenhar_drone_safepath, desenhar_vitima_humanizada, ESTADO_AGUARDANDO, ESTADO_MOVIMENTO, ESTADO_ATENDIMENTO, ESTADO_CONCLUIDA, VITIMA_AGUARDANDO, VITIMA_LOCALIZADA
from efeitos_domesticos_v3 import desenhar_incendio, desenhar_fumaca

W,H,FPS=1600,900,60; CELL=32; OX=38; OY=62; ROWS,COLS=24,34
BASE=(22,2)
SPAWN_VICTIMS=[(3,5),(5,8),(3,16),(5,19),(3,27),(6,30),(10,5),(12,8),(9,17),(12,19),(9,27),(12,30),(17,6),(20,8),(17,17),(20,19),(17,27),(20,30)]
SAFE_ZONE={(l,c) for l in range(19,24) for c in range(0,8)}
VICTIMS=[]
BG=(1,3,5); WALL=(20,27,33); FLOOR=(26,33,39); TEXT=(228,235,239); MUTED=(126,142,154); GREEN=(69,221,151); AMBER=(239,180,64); RED=(235,83,70); BLUE=(61,153,229)
DEADZONE=.18; SPEED=4.5; PROPAGACAO=2.0

def mapa_base():
 m=[[0 for _ in range(COLS)] for _ in range(ROWS)]
 for l in range(ROWS):m[l][0]=m[l][-1]=1
 for c in range(COLS):m[0][c]=m[-1][c]=1
 for c in range(3,31):
  if c not in {8,17,27}:m[7][c]=1
 for c in range(1,32):
  if c not in {5,14,24,30}:m[15][c]=1
 for l in range(1,23):
  if l not in {4,11,20}:m[l][11]=1
 for l in range(1,23):
  if l not in {3,10,19}:m[l][22]=1
 for p in {(2,4),(3,4),(9,3),(10,3),(2,15),(3,15),(9,16),(10,16),(17,5),(18,5),(17,25),(18,26),(4,25),(12,29),(2,6),(5,6),(2,18),(5,18),(9,6),(12,6),(9,29),(12,27),(17,8),(20,6),(17,18),(20,18)}:m[p[0]][p[1]]=6
 return m
MAP=mapa_base()
def walkable_float(l,c,escombros):
 for y,x in ((l-.27,c-.27),(l-.27,c+.27),(l+.27,c-.27),(l+.27,c+.27)):
  li=int(round(y));ci=int(round(x))
  if not (0<=li<ROWS and 0<=ci<COLS) or MAP[li][ci]!=0 or (li,ci) in escombros:return False
 return True
def center_grid(l,c):return (OX+c*CELL+CELL//2,OY+l*CELL+CELL//2)
def room_for(l,c):
 if l<7:return 'SALA' if c<11 else ('ESCRITORIO' if c<22 else 'QUARTOS')
 if l<15:return 'COZINHA' if c<11 else ('CORREDOR CENTRAL' if c<22 else 'ALA LATERAL')
 return 'GARAGEM' if c<11 else ('BASE TECNICA' if c<22 else 'LAVANDERIA')
def floor_color(l,c):
 n=room_for(l,c)
 return (44,37,31) if n in {'SALA','ESCRITORIO','QUARTOS'} else ((35,45,47) if n in {'COZINHA','LAVANDERIA'} else (29,37,44))
def draw_furniture(t,l,c,v):
 x,y=center_grid(l,c)
 if v!=6:return
 n=room_for(l,c)
 if n in {'SALA','QUARTOS'}:
  pygame.draw.rect(t,(78,98,111),(x-12,y-8,24,16),border_radius=5);pygame.draw.line(t,(113,141,153),(x,y-7),(x,y+7),2)
 elif n in {'COZINHA','LAVANDERIA'}:
  pygame.draw.rect(t,(157,165,165),(x-12,y-11,24,22),border_radius=4);pygame.draw.circle(t,(61,103,119),(x,y),6,2)
 else:
  pygame.draw.rect(t,(121,80,47),(x-12,y-8,24,16),border_radius=4);pygame.draw.rect(t,(186,128,71),(x-8,y-5,16,10),2)
def draw_world(tela,escombros,font):
 for l,row in enumerate(MAP):
  for c,v in enumerate(row):
   r=pygame.Rect(OX+c*CELL,OY+l*CELL,CELL-1,CELL-1);pygame.draw.rect(tela,WALL if v==1 else floor_color(l,c),r,border_radius=2);pygame.draw.rect(tela,(35,44,52),r,1,border_radius=2);draw_furniture(tela,l,c,v)
 for l,c in escombros:
  x,y=center_grid(l,c);pygame.draw.polygon(tela,(102,82,66),[(x-12,y+9),(x-4,y-10),(x+5,y+5)]);pygame.draw.circle(tela,(157,130,94),(x+8,y-5),8);pygame.draw.circle(tela,(68,58,51),(x-7,y+6),6)
 for text,p in [('BASE',BASE),('SALA',(2,2)),('COZINHA',(9,2)),('QUARTOS',(2,24)),('GARAGEM',(17,2)),('LAVANDERIA',(17,24))]:
  x,y=center_grid(*p);tela.blit(font.render(text,True,MUTED),(x-14,y-14))
def cone_light(tela,l,c,angle,on):
 escuro=pygame.Surface((W,H),pygame.SRCALPHA);escuro.fill((0,0,0,242 if on else 251))
 if on:
  x,y=center_grid(l,c);length=220;spread=.38;pts=[(x,y),(x+math.cos(angle-spread)*length,y+math.sin(angle-spread)*length),(x+math.cos(angle)*length*1.10,y+math.sin(angle)*length*1.10),(x+math.cos(angle+spread)*length,y+math.sin(angle+spread)*length)];pygame.draw.polygon(escuro,(0,0,0,0),pts);pygame.draw.circle(escuro,(0,0,0,36),(x,y),38)
 tela.blit(escuro,(0,0))
def axis(v):return 0.0 if abs(v)<DEADZONE else math.copysign((abs(v)-DEADZONE)/(1-DEADZONE),v)
def init_pad():
 pygame.joystick.init()
 if pygame.joystick.get_count()==0:return None
 j=pygame.joystick.Joystick(0);j.init();return j
def pad_axes(j):
 if not j:return (0,0,0,0)
 n=j.get_numaxes();lx=axis(j.get_axis(0)) if n>0 else 0;ly=axis(j.get_axis(1)) if n>1 else 0;rx=axis(j.get_axis(2)) if n>3 else 0;ry=axis(j.get_axis(3)) if n>3 else 0
 if n>4 and abs(rx)+abs(ry)<.12:rx=axis(j.get_axis(3));ry=axis(j.get_axis(4))
 return lx,ly,rx,ry
def sortear_vitimas(rng):
 escolhas=[p for p in SPAWN_VICTIMS if MAP[p[0]][p[1]]==0 and p not in SAFE_ZONE]
 return rng.sample(escolhas,3)
def novo_estado(posicoes):return [{'pos':p,'integridade':100.0,'localizada':False,'resgatada':False} for p in posicoes]
def score(vitimas,tempo,distancia):return max(0,int(sum(v['resgatada'] for v in vitimas)*1200+sum(v['integridade'] for v in vitimas if v['resgatada'])*5-tempo*8-distancia*2))
def livres(escombros,vitimas):return [(a,b) for a in range(2,ROWS-2) for b in range(2,COLS-2) if MAP[a][b]==0 and (a,b) not in escombros and (a,b) not in vitimas and (a,b) not in SAFE_ZONE]
def proximo_perigo(rng,fogos,fumacas,escombros,l,c,vitimas):
 candidatos=livres(escombros,[v['pos'] for v in vitimas])
 # 40% cria foco independente em outro ambiente; 35% propaga foco; 25% derruba escombro perto do jogador.
 r=rng.random()
 if r<.25:
  zonas=[p for p in candidatos if room_for(*p) in {'COZINHA','LAVANDERIA','SALA','QUARTOS','GARAGEM'} and p not in fogos]
  if zonas:fogos.append(rng.choice(zonas));return 'Novo foco surgiu em outro comodo.'
 if r<.55 and fogos:
  f=rng.choice(fogos);adj=[p for p in ((f[0]-1,f[1]),(f[0]+1,f[1]),(f[0],f[1]-1),(f[0],f[1]+1)) if p in candidatos and p not in fogos]
  if adj:fogos.append(rng.choice(adj));return 'O fogo se alastrou rapidamente.'
 perto=[p for p in candidatos if 1.8<math.hypot(p[0]-l,p[1]-c)<5.2 and p not in fogos]
 if perto:escombros.add(rng.choice(perto));return 'Escombros cairam a frente do SafePath.'
 if fogos:
  f=rng.choice(fogos);adj=[p for p in candidatos if abs(p[0]-f[0])+abs(p[1]-f[1])<=3 and p not in fumacas]
  if adj:fumacas.append(rng.choice(adj));return 'A fumaca se espalhou pelo ambiente.'
 return 'O sinistro continua evoluindo.'
def classificacao(pontos,failed):
 if failed:return 0,'FALHA OPERACIONAL'
 if pontos>=4200:return 5,'EXCEPCIONAL'
 if pontos>=3500:return 4,'EXCELENTE'
 if pontos>=2800:return 3,'BOM'
 if pontos>=2000:return 2,'REGULAR'
 return 1,'CRITICO'

def desenhar_estrela(tela,centro,raio,preenchida):
 pontos=[]
 for i in range(10):
  ang=-math.pi/2+i*math.pi/5;r=raio if i%2==0 else raio*.44;pontos.append((centro[0]+math.cos(ang)*r,centro[1]+math.sin(ang)*r))
 if preenchida:pygame.draw.polygon(tela,AMBER,pontos);pygame.draw.polygon(tela,(255,218,108),pontos,2)
 else:pygame.draw.polygon(tela,(92,104,113),pontos,3)
def desenhar_maca(tela,rect,ocupada,tempo_ms,indice):
 pygame.draw.ellipse(tela,(0,0,0,90),(rect.x+3,rect.bottom-3,rect.w-6,9))
 pygame.draw.rect(tela,(106,117,124),(rect.x+4,rect.y+4,rect.w-8,rect.h-8),border_radius=6)
 pygame.draw.rect(tela,(213,220,221),(rect.x+7,rect.y+6,rect.w-14,rect.h-14),border_radius=5)
 pygame.draw.rect(tela,(69,115,137),(rect.x+10,rect.y+10,rect.w-20,rect.h-20),border_radius=4)
 for x in (rect.x+9,rect.right-9):pygame.draw.circle(tela,(23,29,34),(x,rect.bottom+1),5);pygame.draw.circle(tela,(129,143,150),(x,rect.bottom+1),2)
 pygame.draw.rect(tela,GREEN if ocupada else (75,86,94),rect,2,border_radius=7)
 if ocupada:desenhar_vitima_humanizada(tela,rect.centerx,rect.centery,VITIMA_LOCALIZADA,tempo_ms,escala=.30)
 fonte=pygame.font.SysFont('segoeui',10,bold=True);tela.blit(fonte.render(f'MACA {indice+1}',True,GREEN if ocupada else MUTED),(rect.x+5,rect.y-14))
def main():
 pygame.init();ex=ExibicaoResponsiva(W,H,'SafePath Rescue V4.5 - Operacao Blackout',True,(1400,800));tela=ex.superficie;clock=pygame.time.Clock();font=pygame.font.SysFont('segoeui',15);small=pygame.font.SysFont('segoeui',12);bold=pygame.font.SysFont('segoeui',21,bold=True);title=pygame.font.SysFont('segoeui',28,bold=True)
 pad=init_pad();rng=random.Random();l=float(BASE[0]);c=float(BASE[1]);angle=-math.pi/2;light=True;posicoes_vitimas=sortear_vitimas(rng);vitimas=novo_estado(posicoes_vitimas);carregando=None;distance=0.;started=False;running=True;paused=False;tempo=0.;hazard_t=0.;smoke_t=0.;fogos=[(9,5),(18,27)];fumacas=[(9,6)];escombros=set();message='Pressione ESPACO ou X para iniciar.';finished=False;failed=False
 def reset():
  nonlocal l,c,angle,light,posicoes_vitimas,vitimas,carregando,distance,started,paused,tempo,hazard_t,smoke_t,fogos,fumacas,escombros,message,finished,failed
  l,c=map(float,BASE);angle=-math.pi/2;light=True;posicoes_vitimas=sortear_vitimas(rng);vitimas=novo_estado(posicoes_vitimas);carregando=None;distance=0;started=False;paused=False;tempo=hazard_t=smoke_t=0;fogos=[(9,5),(18,27)];fumacas=[(9,6)];escombros=set();message='Missao reiniciada. Vitimas em novas posicoes.';finished=False;failed=False
 while running:
  dt=min(.04,clock.tick(FPS)/1000.);mouse=ex.converter_mouse()
  for ev in pygame.event.get():
   if ev.type==pygame.QUIT:running=False;continue
   if ev.type==pygame.JOYDEVICEADDED and pad is None:pad=init_pad();message='Controle PS4 conectado.'
   if ev.type==pygame.JOYDEVICEREMOVED:pad=init_pad();message='Controle desconectado; teclado disponivel.'
   if ex.processar_evento(ev):continue
   if ev.type==pygame.KEYDOWN:
    if ev.key==pygame.K_ESCAPE:running=False
    elif ev.key==pygame.K_SPACE:started=True;paused=False;message='Resgate as tres vitimas antes que a integridade acabe.'
    elif ev.key==pygame.K_f:light=not light
    elif ev.key==pygame.K_r:reset()
    elif ev.key==pygame.K_e:
     for i,v in enumerate(vitimas):
      if v['localizada'] and not v['resgatada'] and carregando is None and math.hypot(l-v['pos'][0],c-v['pos'][1])<.7:carregando=i;message=f'Vitima {i+1} estabilizada. Retorne a base.'
   if ev.type==pygame.JOYBUTTONDOWN:
    if ev.button==0:
     if not started:started=True;message='Operacao iniciada pelo controle.'
     else:
      for i,v in enumerate(vitimas):
       if v['localizada'] and not v['resgatada'] and carregando is None and math.hypot(l-v['pos'][0],c-v['pos'][1])<.7:carregando=i;message=f'Vitima {i+1} estabilizada. Retorne a base.'
    elif ev.button in {2,3}:light=not light
    elif ev.button in {6,9}:paused=not paused
  dx=dy=0.
  if started and not paused and not finished and not failed:
   tempo+=dt;hazard_t+=dt;smoke_t+=dt
   if hazard_t>=PROPAGACAO:hazard_t=0;message=proximo_perigo(rng,fogos,fumacas,escombros,l,c,vitimas)
   if smoke_t>=1.25:
    smoke_t=0
    for f in list(fogos):
     adj=[p for p in livres(escombros,[v['pos'] for v in vitimas]) if abs(p[0]-f[0])+abs(p[1]-f[1])<=3 and p not in fumacas]
     if adj and rng.random()<.82:fumacas.append(rng.choice(adj))
    if len(fogos)>18:fogos[:]=fogos[-18:]
    if len(fumacas)>28:fumacas[:]=fumacas[-28:]
    if len(escombros)>14:
     for antigo in list(escombros)[:len(escombros)-14]:escombros.discard(antigo)
   for v in vitimas:
    if not v['resgatada']:
     fogo_prox=sum(math.hypot(v['pos'][0]-f[0],v['pos'][1]-f[1])<4 for f in fogos);fum_prox=sum(math.hypot(v['pos'][0]-f[0],v['pos'][1]-f[1])<4 for f in fumacas);v['integridade']=max(0,v['integridade']-dt*(.65+fogo_prox*.75+fum_prox*.25))
   keys=pygame.key.get_pressed();dx=float(keys[pygame.K_d] or keys[pygame.K_RIGHT])-float(keys[pygame.K_a] or keys[pygame.K_LEFT]);dy=float(keys[pygame.K_s] or keys[pygame.K_DOWN])-float(keys[pygame.K_w] or keys[pygame.K_UP]);lx,ly,rx,ry=pad_axes(pad)
   if abs(lx)+abs(ly)>.05:dx,dy=lx,ly
   mag=math.hypot(dx,dy)
   if mag>1:dx/=mag;dy/=mag
   nc=c+dx*SPEED*dt;nl=l+dy*SPEED*dt
   if walkable_float(l,nc,escombros):c=nc
   if walkable_float(nl,c,escombros):l=nl
   distance+=math.hypot(dx,dy)*SPEED*dt
   if abs(rx)+abs(ry)>.12:angle=math.atan2(ry,rx)
   elif abs(dx)+abs(dy)>.05:angle=math.atan2(dy,dx)
  if mouse and not pad:
   x,y=center_grid(l,c);angle=math.atan2(mouse[1]-y,mouse[0]-x)
  for i,v in enumerate(vitimas):
   if not v['resgatada'] and math.hypot(l-v['pos'][0],c-v['pos'][1])<.7 and not v['localizada']:v['localizada']=True;message=f'Vitima {i+1} localizada. Pressione E ou X.'
  if carregando is not None and math.hypot(l-BASE[0],c-BASE[1])<.6:
   vitimas[carregando]['resgatada']=True;message=f'Vitima {carregando+1} entregue na maca de recuperacao.';carregando=None
   if all(v['resgatada'] for v in vitimas):finished=True;message='OPERACAO CONCLUIDA. Tres vitimas resgatadas.'
  if any(v['integridade']<=0 and not v['resgatada'] for v in vitimas):
   failed=True;message='FALHA OPERACIONAL. Uma vitima perdeu toda a integridade.'
  tela.fill(BG);draw_world(tela,escombros,small);tm=pygame.time.get_ticks()
  fogos_visiveis=sorted(fogos,key=lambda p:math.hypot(p[0]-l,p[1]-c))[:10]
  fumacas_visiveis=sorted(fumacas,key=lambda p:math.hypot(p[0]-l,p[1]-c))[:14]
  for p in fogos_visiveis:desenhar_incendio(tela,p,OX,OY,CELL,75,tm)
  for p in fumacas_visiveis:desenhar_fumaca(tela,p,OX,OY,CELL,62,tm)
  # Centro de recuperacao protegido: tres macas profissionais.
  bx,by=center_grid(*BASE)
  for i,v in enumerate(vitimas):
   mr=pygame.Rect(bx+26+i*66,by-35,59,31);desenhar_maca(tela,mr,v['resgatada'],tm,i)
   if not v['resgatada'] and carregando!=i:
    vx,vy=center_grid(*v['pos']);desenhar_vitima_humanizada(tela,vx,vy,VITIMA_LOCALIZADA if v['localizada'] else VITIMA_AGUARDANDO,tm,escala=.42)
  x,y=center_grid(l,c);state=ESTADO_CONCLUIDA if finished else (ESTADO_ATENDIMENTO if carregando is not None else (ESTADO_MOVIMENTO if started and not paused else ESTADO_AGUARDANDO));desenhar_drone_safepath(tela,x,y,angle,state,tm,escala=.55);cone_light(tela,l,c,angle,light)
  pygame.draw.rect(tela,(10,18,25),(1160,62,400,760),border_radius=16);pygame.draw.rect(tela,(44,64,78),(1160,62,400,760),1,border_radius=16);tela.blit(title.render('OPERACAO BLACKOUT',True,TEXT),(1180,85));tela.blit(font.render('Modulo 3 • tres vitimas • desastre ativo',True,AMBER),(1182,125))
  controller=pad.get_name() if pad else 'NAO DETECTADO';yy=165
  for a,b,col in [('Estado','FALHA' if failed else ('CONCLUIDA' if finished else ('PAUSADO' if paused else ('EM TRANSPORTE' if carregando is not None else ('EXPLORANDO' if started else 'AGUARDANDO')))),RED if failed else (GREEN if finished else TEXT)),('Tempo',f'{tempo:.1f} s',TEXT),('Controle',controller[:20],TEXT),('Fogo/Fumaca',f'{len(fogos)} / {len(fumacas)}',RED),('Escombros',str(len(escombros)),AMBER),('Pontuacao',str(score(vitimas,tempo,distance)),AMBER)]:tela.blit(font.render(a,True,MUTED),(1182,yy));tela.blit(font.render(b,True,col),(1350,yy));yy+=29
  pygame.draw.rect(tela,(20,31,40),(1180,355,360,245),border_radius=10);tela.blit(bold.render('VITIMAS',True,GREEN),(1195,370))
  for i,v in enumerate(vitimas):
   st='RESGATADA' if v['resgatada'] else ('EM TRANSPORTE' if carregando==i else ('LOCALIZADA' if v['localizada'] else 'NAO LOCALIZADA'));col=GREEN if v['resgatada'] else (BLUE if v['localizada'] else MUTED);y0=410+i*61;tela.blit(font.render(f'Vitima {i+1}: {st}',True,col),(1195,y0));tela.blit(small.render(f'Vida {v["integridade"]:.0f}%',True,TEXT),(1195,y0+22));pygame.draw.rect(tela,(7,12,17),(1320,y0+25,195,9),border_radius=4);pygame.draw.rect(tela,GREEN if v['integridade']>55 else (AMBER if v['integridade']>25 else RED),(1320,y0+25,int(195*v['integridade']/100),9),border_radius=4)
  for i,line in enumerate([message[i:i+42] for i in range(0,len(message),42)]):tela.blit(font.render(line,True,AMBER),(1182,635+i*21))
  if finished or failed:
   pontos=score(vitimas,tempo,distance);estrelas,nivel=classificacao(pontos,failed)
   caixa=pygame.Rect(360,250,520,300);pygame.draw.rect(tela,(11,20,28),caixa,border_radius=18);pygame.draw.rect(tela,RED if failed else GREEN,caixa,2,border_radius=18)
   cab='FALHA OPERACIONAL' if failed else 'OPERACAO CONCLUIDA';tela.blit(title.render(cab,True,RED if failed else GREEN),title.render(cab,True,RED if failed else GREEN).get_rect(center=(caixa.centerx,caixa.y+48)))
   for i in range(5):desenhar_estrela(tela,(caixa.centerx-96+i*48,caixa.y+105),18,i<estrelas)
   tela.blit(bold.render(nivel,True,TEXT),bold.render(nivel,True,TEXT).get_rect(center=(caixa.centerx,caixa.y+150)))
   linhas=[f'Pontuacao: {pontos}',f'Tempo: {tempo:.1f} s • Vida media: {sum(v["integridade"] for v in vitimas)/3:.0f}%',f'Vitimas: {sum(v["resgatada"] for v in vitimas)}/3 • Escombros: {len(escombros)}','R reiniciar • ESC voltar ao menu']
   for i,linha in enumerate(linhas):tela.blit(font.render(linha,True,TEXT if i<3 else MUTED),font.render(linha,True,TEXT if i<3 else MUTED).get_rect(center=(caixa.centerx,caixa.y+190+i*24)))
  tela.blit(title.render('MISSAO 3  •  CASA ESCURA AMPLIADA',True,TEXT),(38,24));ex.apresentar()
 pygame.quit()
if __name__=='__main__':main()
