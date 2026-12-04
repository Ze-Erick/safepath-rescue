from __future__ import annotations
import pygame

COR={"panel":(16,25,33),"card":(25,37,47),"card2":(30,44,55),"text":(232,239,243),"muted":(151,168,180),"green":(69,221,151),"blue":(61,153,229),"amber":(239,180,64),"red":(235,83,70),"smoke":(166,177,185)}

def _card(tela,rect,titulo,fonte_titulo):
    pygame.draw.rect(tela,COR["card"],rect,border_radius=10); pygame.draw.rect(tela,(48,66,79),rect,1,border_radius=10)
    tela.blit(fonte_titulo.render(titulo,True,COR["green"]),(rect.x+12,rect.y+9))
def _text(tela,font,text,x,y,color=None): tela.blit(font.render(str(text),True,color or COR["text"]),(x,y))
def _bar(tela,x,y,w,valor,color):
    pygame.draw.rect(tela,(12,19,25),(x,y,w,8),border_radius=4); pygame.draw.rect(tela,color,(x,y,int(w*max(0,min(1,valor))),8),border_radius=4)
def _wrap(font,text,maxw):
    linhas=[]; atual=''
    for p in str(text).split():
        teste=(atual+' '+p).strip()
        if font.size(teste)[0]>maxw and atual: linhas.append(atual); atual=p
        else: atual=teste
    if atual: linhas.append(atual)
    return linhas

def cor_historico(linha):
    t=linha.lower()
    if 'fogo' in t or 'incendio' in t:return COR['red']
    if 'fumaca' in t:return COR['smoke']
    if 'escombro' in t or 'estrutural' in t:return COR['amber']
    if 'rejeitado' in t or 'limite' in t:return (126,139,149)
    if 'vitima' in t or 'concluida' in t:return COR['green']
    if 'retorno' in t or 'rota' in t:return COR['blue']
    return COR['muted']

def desenhar_painel_premium(tela,panel_x,panel_w,estado,motor,diretor,fase,pausado,analisando,automatico,tempo_missao,tempo_ida,tempo_retorno,eventos_aceitos,eventos_rejeitados,rota_ativa,indice_rota,historico,selecionado,botao_reiniciar,fonte,small,bold):
    pygame.draw.rect(tela,COR['panel'],(panel_x,94,panel_w,750),border_radius=16)
    _text(tela,bold,'CENTRAL SAFEPATH',panel_x+20,109,COR['green']); _text(tela,small,'Monitoramento e resposta ao sinistro',panel_x+20,134,COR['muted'])
    left=panel_x+18; right=panel_x+278; w1=244; w2=252
    # Missão
    r=pygame.Rect(left,158,w1,132); _card(tela,r,'MISSÃO',bold)
    nomes={'IDA':'EM DESLOCAMENTO','RESGATE':'RESGATANDO','RETORNO':'RETORNANDO','CONCLUIDA':'CONCLUÍDA'}
    status='ANALISANDO' if analisando>0 else ('PAUSADO' if pausado else nomes[fase])
    _text(tela,small,f'Fase  {nomes[fase]}',r.x+12,r.y+39)
    _text(tela,small,f'SafePath  {status}',r.x+12,r.y+59,COR['blue'] if fase!='CONCLUIDA' else COR['green'])
    _text(tela,small,f'Tempo  {tempo_missao:.1f}s',r.x+12,r.y+79)
    _text(tela,small,f'Diretor  {"ATIVO" if automatico else "PAUSADO"}',r.x+12,r.y+99,COR['green'] if automatico else COR['muted'])
    # Ambiente
    r=pygame.Rect(left,300,w1,132); _card(tela,r,'AMBIENTE',bold)
    fogos=sum(1 for a in estado.ambiente.values() if a.fogo>0); fumacas=sum(1 for a in estado.ambiente.values() if a.fumaca>0); escombros=sum(1 for row in estado.mapa for v in row if v==9)
    risco='CRÍTICO' if fogos>=3 or escombros>=3 else ('ALTO' if fogos>=2 or fumacas>=3 else ('MODERADO' if fogos or fumacas else 'BAIXO'))
    risco_cor=COR['red'] if risco=='CRÍTICO' else (COR['amber'] if risco in {'ALTO','MODERADO'} else COR['green'])
    _text(tela,small,f'Fogo ativo  {fogos}',r.x+12,r.y+39,COR['red']); _text(tela,small,f'Fumaça  {fumacas} regiões',r.x+12,r.y+59,COR['smoke']); _text(tela,small,f'Escombros  {escombros}',r.x+12,r.y+79,COR['amber']); _text(tela,small,f'Risco  {risco}',r.x+12,r.y+99,risco_cor)
    # Navegação
    r=pygame.Rect(left,442,w1,145); _card(tela,r,'NAVEGAÇÃO',bold)
    restante=max(0,len(rota_ativa)-indice_rota-1); progresso=1-(restante/max(1,len(rota_ativa)-1))
    _text(tela,small,f'Progresso  {int(progresso*100)}%',r.x+12,r.y+39); _bar(tela,r.x+12,r.y+59,r.w-24,progresso,COR['green'])
    _text(tela,small,f'Rota restante  {restante} células',r.x+12,r.y+77); _text(tela,small,f'Recálculos  {estado.recalculos}',r.x+12,r.y+97); _text(tela,small,f'Eventos  {eventos_aceitos} aceitos / {eventos_rejeitados} rejeitados',r.x+12,r.y+117)
    # Vítima / resultado
    r=pygame.Rect(left,597,w1,126); _card(tela,r,'VÍTIMA',bold)
    vit={'IDA':'AGUARDANDO','RESGATE':'ESTABILIZANDO','RETORNO':'EM TRANSPORTE','CONCLUIDA':'RESGATADA'}[fase]
    _text(tela,bold,vit,r.x+12,r.y+42,COR['green'] if fase=='CONCLUIDA' else COR['blue'])
    if fase=='CONCLUIDA':
        _text(tela,small,f'Ida {tempo_ida:.1f}s  •  Retorno {tempo_retorno:.1f}s',r.x+12,r.y+72); _text(tela,small,f'Total {tempo_missao:.1f}s  •  Eventos {eventos_aceitos}',r.x+12,r.y+94)
    else: _text(tela,small,'Operação de resgate monitorada',r.x+12,r.y+76,COR['muted'])
    # Controles rápidos
    r=pygame.Rect(right,158,w2,103); _card(tela,r,'EVENTOS',bold)
    itens=[('F1','FOGO','criar_fogo',COR['red']),('F2','FUMAÇA','aumentar_fumaca',COR['smoke']),('F3','ESCOMBRO','criar_escombro',COR['amber'])]
    x=r.x+10
    for tecla,nome,tipo,cor in itens:
        ativo=getattr(selecionado,'value',str(selecionado))==tipo; box=pygame.Rect(x,r.y+39,73,48); pygame.draw.rect(tela,COR['card2'] if ativo else (20,30,39),box,border_radius=7); pygame.draw.rect(tela,cor if ativo else (50,65,75),box,1,border_radius=7); _text(tela,small,tecla,box.x+7,box.y+6,cor); _text(tela,small,nome,box.x+7,box.y+25,COR['text']); x+=80
    # histórico
    r=pygame.Rect(right,271,w2,452); _card(tela,r,'HISTÓRICO CAUSAL',bold)
    y=r.y+39
    for linha in historico[-8:]:
        cor=cor_historico(linha); pygame.draw.circle(tela,cor,(r.x+12,y+7),3)
        partes=_wrap(small,linha,r.w-34)
        for p in partes[:2]: _text(tela,small,p,r.x+22,y,cor); y+=15
        y+=7
        if y>r.bottom-18:break
    # botão
    corb=(55,72,84); pygame.draw.rect(tela,corb,botao_reiniciar,border_radius=9); pygame.draw.rect(tela,COR['amber'],botao_reiniciar,2,border_radius=9); _text(tela,bold,'R  REINICIAR MISSÃO',botao_reiniciar.x+22,botao_reiniciar.y+12,COR['amber'])
