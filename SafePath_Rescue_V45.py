from __future__ import annotations
import subprocess
import sys
from pathlib import Path
import pygame
from exibicao_responsiva_v44 import ExibicaoResponsiva
from simulacao_residencia_v44 import main as executar_missao_padrao

LARGURA, ALTURA, FPS = 1280, 760, 60
SRC = Path(__file__).resolve().parent
ARQ_PADRAO = SRC / "simulacao_residencia_v44.py"
ARQ_DINAMICA = SRC / "missao_dinamica_visual_v45.py"
C = {"bg":(12,18,24),"card":(29,40,50),"hover":(38,52,64),"line":(65,81,94),"text":(238,243,246),"muted":(157,171,182),"green":(69,221,151),"blue":(61,153,229),"purple":(142,91,217),"amber":(239,180,64),"red":(235,83,70)}

def sombra(tela,r):
 s=pygame.Surface((r.w+14,r.h+14),pygame.SRCALPHA);pygame.draw.rect(s,(0,0,0,90),(8,8,r.w,r.h),border_radius=18);tela.blit(s,(r.x-2,r.y-2))
def cartao(tela,r,numero,titulo,sub,linhas,cor,fontes,hover=False,bloqueado=False):
 sombra(tela,r);pygame.draw.rect(tela,C["hover"] if hover else C["card"],r,border_radius=16);pygame.draw.rect(tela,cor if hover else C["line"],r,2 if hover else 1,border_radius=16);pygame.draw.rect(tela,cor,(r.x,r.y,7,r.h),border_radius=4)
 badge=pygame.Rect(r.x+22,r.y+20,50,50);pygame.draw.rect(tela,cor,badge,border_radius=12);txt=fontes["num"].render(numero,True,(16,22,25));tela.blit(txt,txt.get_rect(center=badge.center))
 tela.blit(fontes["titulo"].render(titulo,True,C["text"]),(r.x+88,r.y+20));tela.blit(fontes["sub"].render(sub,True,cor),(r.x+88,r.y+51));y=r.y+88
 for item in linhas:
  pygame.draw.circle(tela,cor,(r.x+92,y+7),3);tela.blit(fontes["det"].render(item,True,C["muted"]),(r.x+104,y));y+=21
 if bloqueado:
  selo=pygame.Rect(r.right-176,r.y+22,148,30);pygame.draw.rect(tela,(54,47,69),selo,border_radius=8);pygame.draw.rect(tela,C["purple"],selo,1,border_radius=8);tela.blit(fontes["selo"].render("EM DESENVOLVIMENTO",True,C["purple"]),(selo.x+10,selo.y+8))
def executar(arquivo,identificador):
 if getattr(sys,"frozen",False):cmd=[sys.executable,"--mission",identificador];cwd=str(Path(sys.executable).resolve().parent)
 else:
  if not arquivo.exists():raise FileNotFoundError(f"Arquivo da missao inexistente: {arquivo}")
  cmd=[sys.executable,str(arquivo)];cwd=str(SRC.parent)
 r=subprocess.run(cmd,cwd=cwd,check=False)
 if r.returncode!=0:raise RuntimeError(f"A missao terminou com codigo {r.returncode}.")
def main():
 pygame.init();ex=ExibicaoResponsiva(1280,760,"SafePath Rescue V4.5",True,(1280,760));tela=ex.superficie;clock=pygame.time.Clock()
 f={"logo":pygame.font.SysFont("segoeui",38,bold=True),"tag":pygame.font.SysFont("segoeui",16),"titulo":pygame.font.SysFont("segoeui",20,bold=True),"sub":pygame.font.SysFont("segoeui",14,bold=True),"det":pygame.font.SysFont("segoeui",12),"num":pygame.font.SysFont("segoeui",22,bold=True),"selo":pygame.font.SysFont("segoeui",9,bold=True),"status":pygame.font.SysFont("segoeui",13,bold=True)}
 cards=[pygame.Rect(75,285,355,300),pygame.Rect(463,285,355,300),pygame.Rect(851,285,355,300)];status="Selecione uma missao";status_cor=C["muted"];run=True
 while run:
  clock.tick(FPS);mouse=ex.converter_mouse() or (-1,-1);hov=[r.collidepoint(mouse) for r in cards]
  for ev in pygame.event.get():
   if ev.type==pygame.QUIT:run=False;continue
   if ex.processar_evento(ev):continue
   escolha=None
   if ev.type==pygame.KEYDOWN:
    if ev.key in {pygame.K_1,pygame.K_KP1}:escolha=1
    elif ev.key in {pygame.K_2,pygame.K_KP2}:escolha=2
    elif ev.key in {pygame.K_3,pygame.K_KP3}:escolha=3
    elif ev.key==pygame.K_ESCAPE or (ev.key==pygame.K_q and ev.mod&pygame.KMOD_CTRL):run=False
   elif ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
    if hov[0]:escolha=1
    elif hov[1]:escolha=2
    elif hov[2]:escolha=3
   if escolha:
    try:
     if escolha==1:status="Abrindo Missao 1...";status_cor=C["blue"];ex.apresentar();executar(ARQ_PADRAO,"padrao");status="Missao 1 encerrada. Menu disponivel."
     elif escolha==2:status="Abrindo Missao 2...";status_cor=C["green"];ex.apresentar();executar(ARQ_DINAMICA,"dinamica");status="Missao 2 encerrada. Menu disponivel."
     else:status="Abrindo Operacao Blackout...";status_cor=C["purple"];ex.apresentar();executar(SRC / "operacao_blackout_v45.py","blackout");status="Blackout encerrado. Menu disponivel."
    except Exception as erro:status=str(erro);status_cor=C["red"]
  tela.fill(C["bg"]);pygame.draw.circle(tela,(248,179,34),(640,90),42);pygame.draw.rect(tela,(25,31,37),(609,77,62,29),border_radius=10);pygame.draw.circle(tela,C["blue"],(628,88),5);pygame.draw.circle(tela,C["blue"],(652,88),5);pygame.draw.circle(tela,C["green"],(640,100),5)
  logo=f["logo"].render("SAFEPATH RESCUE V4.5",True,C["text"]);tela.blit(logo,logo.get_rect(center=(640,157)));tag=f["tag"].render("Navegacao inteligente • risco dinamico • resgate seguro",True,C["muted"]);tela.blit(tag,tag.get_rect(center=(640,202)));linha=f["status"].render("BFS  +  Logica Fuzzy  +  Diretor Contextual",True,C["green"]);tela.blit(linha,linha.get_rect(center=(640,239)))
  cartao(tela,cards[0],"1","MISSAO 1","RESGATE AUTONOMO",["Base didatica e rota segura","Risco ambiental e velocidade adaptativa","Atendimento e retorno a base"],C["blue"],f,hov[0]);cartao(tela,cards[1],"2","MISSAO 2","CASA DE SINISTRO DINAMICA",["Fogo, fumaca e escombros","Diretor contextual e recalculos","Resgate completo com painel Premium"],C["green"],f,hov[1]);cartao(tela,cards[2],"3","OPERACAO BLACKOUT","EXPERIENCIA JOGAVEL",["Movimento manual e farol orientavel","Casa escura e busca da vitima","Base pronta para controle PS4"],C["purple"],f,hov[2],False)
  st=f["status"].render(status,True,status_cor);tela.blit(st,st.get_rect(center=(640,625)));footer=pygame.Rect(75,665,1130,50);pygame.draw.rect(tela,(21,30,38),footer,border_radius=11);pygame.draw.rect(tela,C["line"],footer,1,border_radius=11);tx=f["det"].render("[1] Resgate Autonomo    [2] Casa Dinamica    [3] Blackout    [F11] Tela cheia    [ESC] Sair",True,C["muted"]);tela.blit(tx,tx.get_rect(center=footer.center));ex.apresentar()
 pygame.quit()
def executar_por_argumento():
 if "--mission" in sys.argv:
  i=sys.argv.index("--mission")
  if i+1>=len(sys.argv):raise RuntimeError("Identificador de missao ausente.")
  m=sys.argv[i+1].lower()
  if m=="padrao":executar_missao_padrao();return
  if m=="dinamica":
   from missao_dinamica_visual_v45 import main as executar_dinamica
   executar_dinamica();return
  if m=="blackout":
   from operacao_blackout_v45 import main as executar_blackout
   executar_blackout();return
  raise RuntimeError(f"Missao desconhecida: {m}")
 main()
if __name__=="__main__":executar_por_argumento()
