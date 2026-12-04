# SafePath Rescue V4.5

Sistema inteligente de simulação de resgate em ambiente doméstico dinâmico, desenvolvido em **Python** e **Pygame**.

## 🎯 Visão geral

O SafePath Rescue combina planejamento de rotas, avaliação de risco, replanejamento e interação manual. A versão V4.5 apresenta três missões progressivas:

1. **Resgate Autônomo:** rota segura, atendimento da vítima e retorno à base.
2. **Casa de Sinistro Dinâmica:** fogo, fumaça e escombros alteram o ambiente durante a ida e o retorno.
3. **Operação Blackout:** experiência jogável com controle PS4, farol independente, vítimas aleatórias, integridade e pontuação.

## ✨ Principais recursos

- Busca em Largura para deslocamento em grade;
- Lógica Fuzzy para classificação de risco;
- SafePath para validar segurança e rota de retorno;
- Diretor Contextual de eventos;
- fogo, fumaça e escombros evolutivos;
- movimento visual fluido;
- controle PS4 via Bluetooth;
- teclado e mouse como fallback;
- três vítimas aleatórias e uma vítima por viagem;
- base protegida e macas de recuperação;
- falha operacional e classificação por estrelas;
- executável PyInstaller no formato onedir.

## ✅ Resultados de validação

| Indicador | Resultado |
|---|---:|
| Arquivos Python ativos compilados | 141 |
| Testes canônicos | 70 aprovados |
| Execuções amplas de regressão | 140 aprovadas |
| Falhas | 0 |
| Teste externo sem Python | Aprovado |
| Controle PS4 no executável | Aprovado |

## 🛠️ Tecnologias

- Python 3.11
- Pygame
- Robot Framework
- PyInstaller
- PowerShell
- BFS
- Lógica Fuzzy

## 📂 Estrutura recomendada

```text
safepath-rescue/
├── src/
├── docs/
├── tests/
├── results/
├── assets/
│   ├── screenshots/
│   └── demo/
├── README.md
├── LICENSE
├── .gitignore
└── requirements.txt
```

## ▶️ Execução pelo código-fonte

```powershell
python src/SafePath_Rescue_V45.py
```

## 🪟 Executável Windows

A distribuição utiliza o formato **onedir**. Baixe o pacote completo na seção **Releases**, extraia todos os arquivos e execute `SafePath_Rescue_V45.exe`.

> A pasta completa é necessária. Não copie somente o arquivo `.exe`.

## 🎮 Controles da Operação Blackout

| Entrada | Ação |
|---|---|
| Analógico esquerdo | Movimento |
| Analógico direito | Farol |
| X | Iniciar ou interagir |
| Quadrado/Triângulo | Ligar ou desligar farol |
| Options | Pausar |
| WASD/setas | Movimento alternativo |
| Mouse | Farol alternativo |

## 🎓 Autoria e contexto

Projeto acadêmico desenvolvido por **Jose Erick Santiago** como parte de um trabalho sobre sistemas inteligentes de resgate em cenários dinâmicos.

A apresentação conjunta contemplou cenários urbano e florestal desenvolvidos por integrantes da equipe. Este repositório documenta a implementação do **cenário doméstico**.

## 📄 Licença

Distribuído sob a licença MIT. Consulte o arquivo `LICENSE`.
