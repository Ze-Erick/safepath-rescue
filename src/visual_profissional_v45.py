from __future__ import annotations
import pygame
from personagens_v3 import *
from transporte_resgate_v43 import desenhar_modulo_transportando_vitima
from efeitos_domesticos_v3 import desenhar_incendio, desenhar_fumaca, desenhar_ondas_calor
PISOS={'SALA':'madeira','JANTAR':'madeira','ESCRITORIO':'laminado','QUARTO':'madeira','COZINHA':'ceramica','CORREDOR':'neutro','BANHEIRO':'ceramica','LAVANDERIA':'ceramica','GARAGEM':'concreto','BASE':'concreto'}
CORES={'madeira':(89,65,47),'laminado':(67,63,59),'ceramica':(66,78,79),'neutro':(50,62,73),'concreto':(53,58,62)}
def _piso(t,r,k):
 pygame.draw.rect(t,CORES[k],r)
 if k in {'madeira','laminado'}:
  for y in range(r.top,r.bottom,11):pygame.draw.line(t,(58,44,35),(r.left,y),(r.right,y),1)
 elif k=='ceramica':
  for x in range(r.left,r.right,21):pygame.draw.line(t,(91,104,104),(x,r.top),(x,r.bottom),1)
  for y in range(r.top,r.bottom,21):pygame.draw.line(t,(91,104,104),(r.left,y),(r.right,y),1)
def _shadow(t,r):pygame.draw.rect(t,(17,21,24),r.move(3,3),border_radius=5)
def _sofa(t,r):_shadow(t,r);pygame.draw.rect(t,(47,91,109),r,border_radius=7);pygame.draw.rect(t,(69,124,139),r.inflate(-8,-9),border_radius=5);pygame.draw.line(t,(31,67,81),(r.centerx,r.top+5),(r.centerx,r.bottom-5),2)
def _chair(t,x,y):pygame.draw.rect(t,(91,61,41),(x,y,13,13),border_radius=3);pygame.draw.line(t,(153,102,57),(x+2,y+2),(x+11,y+11),2)
def _table(t,r,chairs=True):_shadow(t,r);pygame.draw.rect(t,(132,84,48),r,border_radius=5);pygame.draw.rect(t,(193,133,74),r.inflate(-6,-6),2,border_radius=4);[_chair(t,*p) for p in ([(r.left-15,r.centery-6),(r.right+2,r.centery-6),(r.centerx-6,r.top-15),(r.centerx-6,r.bottom+2)] if chairs else [])]
def _bed(t,r):_shadow(t,r);pygame.draw.rect(t,(120,82,63),r,border_radius=5);pygame.draw.rect(t,(218,224,225),r.inflate(-5,-5),border_radius=4);pygame.draw.rect(t,(238,241,241),(r.x+5,r.y+4,r.w-10,10),border_radius=3);pygame.draw.rect(t,(82,119,150),(r.x+5,r.y+16,r.w-10,r.h-21),border_radius=3)
def _wardrobe(t,r):_shadow(t,r);pygame.draw.rect(t,(116,77,45),r,border_radius=3);pygame.draw.line(t,(181,127,72),(r.centerx,r.top+3),(r.centerx,r.bottom-3),2)
def _counter(t,r,sink=True):_shadow(t,r);pygame.draw.rect(t,(145,150,149),r,border_radius=3);pygame.draw.rect(t,(65,84,91),(r.x,r.bottom-6,r.w,6),border_radius=2);sink and pygame.draw.rect(t,(49,96,116),(r.centerx-8,r.y+3,16,r.h-7),border_radius=5)
def _stove(t,r):pygame.draw.rect(t,(42,46,50),r,border_radius=3);[pygame.draw.circle(t,(10,12,14),p,4,1) for p in [(r.x+8,r.y+8),(r.right-8,r.y+8),(r.x+8,r.bottom-8),(r.right-8,r.bottom-8)]]
def _fridge(t,r):_shadow(t,r);pygame.draw.rect(t,(198,207,210),r,border_radius=4);pygame.draw.line(t,(105,114,117),(r.x+3,r.y+14),(r.right-3,r.y+14),1)
def _desk(t,r):_table(t,r,False);pygame.draw.rect(t,(25,31,37),(r.centerx-10,r.y-10,20,12),border_radius=2);pygame.draw.rect(t,(70,82,91),(r.centerx-1,r.y+1,2,7))
def _shelf(t,r):_shadow(t,r);pygame.draw.rect(t,(102,68,43),r,border_radius=3);[pygame.draw.line(t,(176,121,67),(r.x+3,y),(r.right-3,y),2) for y in range(r.y+12,r.bottom,13)]
def _rug(t,r,c):pygame.draw.rect(t,c,r,border_radius=8);pygame.draw.rect(t,tuple(max(0,x-25) for x in c),r,2,border_radius=8)
def _lamp(t,x,y):pygame.draw.line(t,(136,142,144),(x,y),(x,y+18),2);pygame.draw.circle(t,(235,196,91),(x,y),6)
def _window(t,x,y,w):pygame.draw.rect(t,(51,114,143),(x,y,w,8),border_radius=2);pygame.draw.rect(t,(170,216,229),(x+2,y+2,w-4,4));pygame.draw.line(t,(230,240,242),(x+w//2,y+1),(x+w//2,y+7),1)
def _door(t,x,y,col):pygame.draw.line(t,col,(x-12,y+13),(x+12,y-11),5);pygame.draw.arc(t,(144,159,168),(x-14,y-14,29,29),0,1.55,1)
def _label(t,f,n,r):txt=f.render(n,True,(226,234,238));box=txt.get_rect(topleft=(r.x+7,r.y+6));bg=box.inflate(12,6);pygame.draw.rect(t,(18,27,34),bg,border_radius=5);pygame.draw.rect(t,(76,201,146),bg,1,border_radius=5);t.blit(txt,box)
def desenhar_casa_profissional(tela,estado,comodos,map_x,map_y,cell,fonte):
 a={n:pygame.Rect(map_x+c*cell,map_y+l*cell,w*cell,h*cell) for n,(l,c,h,w) in comodos}
 for n,r in a.items():_piso(tela,r,PISOS.get(n,'neutro'));_label(tela,fonte,n,r)
 r=a['SALA'];_rug(tela,pygame.Rect(r.x+35,r.y+86,95,58),(73,54,76));_sofa(tela,pygame.Rect(r.x+20,r.y+48,88,31));_sofa(tela,pygame.Rect(r.x+117,r.y+54,35,48));_table(tela,pygame.Rect(r.x+61,r.y+103,45,24),False);pygame.draw.rect(tela,(27,32,36),(r.right-44,r.y+47,32,9),border_radius=2);_shelf(tela,pygame.Rect(r.x+14,r.bottom-48,24,36));_lamp(tela,r.x+143,r.y+42);_window(tela,r.x+22,r.y+27,48)
 r=a['JANTAR'];_rug(tela,pygame.Rect(r.x+35,r.y+50,120,88),(63,80,74));_table(tela,pygame.Rect(r.x+58,r.y+70,72,37),True);_shelf(tela,pygame.Rect(r.right-35,r.y+38,21,62));pygame.draw.circle(tela,(206,165,73),(r.x+94,r.y+87),7)
 r=a['ESCRITORIO'];_desk(tela,pygame.Rect(r.x+27,r.y+59,78,26));_chair(tela,r.x+60,r.y+96);_shelf(tela,pygame.Rect(r.right-35,r.y+40,21,67));_wardrobe(tela,pygame.Rect(r.x+17,r.bottom-50,22,38));_window(tela,r.x+58,r.y+27,45)
 r=a['QUARTO'];_bed(tela,pygame.Rect(r.x+20,r.y+67,68,46));_wardrobe(tela,pygame.Rect(r.right-32,r.y+38,19,70));_table(tela,pygame.Rect(r.x+98,r.y+78,24,19),False);_desk(tela,pygame.Rect(r.x+20,r.bottom-40,58,20));_window(tela,r.x+23,r.y+27,44)
 r=a['COZINHA'];_counter(tela,pygame.Rect(r.x+20,r.y+32,100,21),True);_stove(tela,pygame.Rect(r.x+24,r.y+78,30,30));_fridge(tela,pygame.Rect(r.right-39,r.y+70,25,48));_table(tela,pygame.Rect(r.x+72,r.y+88,45,24),True);_shelf(tela,pygame.Rect(r.x+127,r.y+30,22,34))
 r=a['BANHEIRO'];pygame.draw.ellipse(tela,(224,230,230),(r.x+14,r.y+58,14,20));pygame.draw.rect(tela,(77,137,160),(r.right-51,r.y+53,31,38),2,border_radius=4);_counter(tela,pygame.Rect(r.x+52,r.y+56,33,19),True);_window(tela,r.x+45,r.y+27,32)
 r=a['LAVANDERIA'];pygame.draw.rect(tela,(211,219,220),(r.x+16,r.y+66,30,31),border_radius=4);pygame.draw.circle(tela,(71,111,128),(r.x+31,r.y+82),10,3);_counter(tela,pygame.Rect(r.x+61,r.y+68,50,21),True);_shelf(tela,pygame.Rect(r.x+119,r.y+48,23,48));_window(tela,r.x+34,r.y+27,42)
 r=a['GARAGEM'];_counter(tela,pygame.Rect(r.x+42,r.y+28,54,13),False);_shelf(tela,pygame.Rect(r.x+112,r.y+19,55,42));pygame.draw.line(tela,(239,184,54),(r.x+22,r.bottom-21),(r.right-22,r.bottom-21),4)
 r=a['BASE'];pygame.draw.rect(tela,(26,46,53),(r.x+27,r.y+32,96,39),border_radius=8);pygame.draw.rect(tela,(76,201,146),(r.x+33,r.y+38,84,27),2,border_radius=7);pygame.draw.line(tela,(239,184,54),(r.x+13,r.bottom-15),(r.right-13,r.bottom-15),5)
 for l,row in enumerate(estado.mapa):
  for c,val in enumerate(row):
   x=map_x+c*cell;y=map_y+l*cell;rect=pygame.Rect(x,y,cell-1,cell-1)
   if val==1:pygame.draw.rect(tela,(15,20,26),rect);inside=rect.inflate(-7,-7);pygame.draw.rect(tela,(66,70,76),inside);pygame.draw.line(tela,(147,149,147),inside.topleft,inside.topright,2);pygame.draw.line(tela,(30,34,38),inside.bottomleft,inside.bottomright,3)
   elif val==9:pygame.draw.circle(tela,(163,136,100),(x+12,y+26),8);pygame.draw.circle(tela,(83,71,61),(x+29,y+15),9);pygame.draw.polygon(tela,(128,102,79),[(x+6,y+17),(x+20,y+4),(x+35,y+29)])
   pygame.draw.rect(tela,(61,73,82),rect,1)
 try:
  from cenario_laboratorio_v45 import PORTAS_DINAMICAS
  for p in PORTAS_DINAMICAS:_door(tela,map_x+p[1]*cell+cell//2,map_y+p[0]*cell+cell//2,(207,73,78) if p in estado.portas_bloqueadas else (180,124,69))
 except Exception:pass
def estado_visual(fase,analisando,pausado):
 if analisando:return ESTADO_RECALCULO
 if fase=='RESGATE':return ESTADO_ATENDIMENTO
 if fase=='CONCLUIDA':return ESTADO_CONCLUIDA
 if pausado:return ESTADO_AGUARDANDO
 return ESTADO_MOVIMENTO
def desenhar_personagens(tela,centro_func,pos_robo,vitima,fase,vitima_resgatada,angulo,tempo_ms,analisando=False,pausado=False):
 x,y=centro_func(pos_robo);desenhar_drone_safepath(tela,x,y,angulo,estado_visual(fase,analisando,pausado),tempo_ms,escala=.72)
 if not vitima_resgatada:vx,vy=centro_func(vitima);desenhar_vitima_humanizada(tela,vx,vy,VITIMA_LOCALIZADA if fase=='RESGATE' else VITIMA_AGUARDANDO,tempo_ms,escala=.55)
 elif fase in {'RETORNO','CONCLUIDA'}:desenhar_modulo_transportando_vitima(tela,x,y,angulo,tempo_ms,escala=.62)
def desenhar_efeitos(tela,ambiente,map_x,map_y,cell,tempo_ms):
 for p,a in ambiente.items():
  if a.fogo:intensidade=min(100,30+a.fogo*22);desenhar_incendio(tela,p,map_x,map_y,cell,intensidade,tempo_ms);desenhar_ondas_calor(tela,p,map_x,map_y,cell,intensidade,tempo_ms)
  if a.fumaca:desenhar_fumaca(tela,p,map_x,map_y,cell,min(100,a.fumaca),tempo_ms)
