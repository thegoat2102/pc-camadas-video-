# Ferramentas de animação e edição (pesquisa de 31/12/2026)

Pedido do Diogo: achar ferramentas e skills de animação 2D, 3D e edição. As skills foram BAIXADAS SÓ PARA REVISÃO, em /home/claude/skills-revisao/, na máquina do Ultron. Nenhuma foi instalada e nenhum script delas foi rodado. Aqui não baixa vídeo do YouTube, então a pesquisa usou títulos, descrições e as páginas ligadas a eles.

## Skills do Claude (baixadas para revisão)

| Skill | O que faz | Custo | Serve para o PC em Camadas? | Link |
| --- | --- | --- | --- | --- |
| claude-talking-avatar | De uma imagem de personagem e uma narração, faz um cartoon falando. A boca é desenhada na linha dos lábios e mexe com Rhubarb (formas de boca por som) multiplicado pelo volume. Faz piscadas, inclinações de cabeça e troca de pose quando um trecho é dito. Exporta MP4 ou camada transparente para sobrepor. | Grátis (Rhubarb + Remotion). As poses vêm de qualquer gerador de imagem; o Orion já gera. | SIM, é a mais próxima do pedido: boca sincronizada de verdade, pose ligada ao que é dito, camada transparente por cima dos nossos vídeos 3D. Precisa das poses 2D do personagem. | github.com/naveenslog/claude-talking-avatar |
| claude-2D-animation (storytime) | Clipes 2D curtos com boca sincronizada, som e "atuação": poses seguradas, preparação, quadros intermediários, exagero e piscadas. Avisa que o erro mais comum é ficar "slide show", com uma pose só, boca mexendo e zoom. | Grátis, mas o script openrouter.py usa uma chave paga do OpenRouter para gerar desenhos. Dá para usar outro gerador. | SIM, como método de atuação (andar, gesto com antecipação). O estilo é traço preto grosso. | github.com/sanskarprajapati/claude-2D-animation |
| remotion-dev/skills | Skills oficiais do Remotion: boas práticas, criação, multimídia. | Grátis para uso individual. Empresa grande paga licença. | SIM: já usamos Remotion nas legendas. Ajuda a montar cenas, escala e zoom do personagem. | github.com/remotion-dev/skills |
| explainer-video | Vídeo explicativo animado em Remotion, com personagens e cenários gerados por IA, vozes, música, efeitos e legendas. | Os geradores de imagem e de som podem ser pagos. | Talvez. Tem ideias de nível de áudio e checagem de layout. | github.com/tevins-studio/explainer-video-skill |
| 2d-animation-skill | Animação 2D genérica com template JS (film-template.mjs). | Grátis | Pouco. É mais simples que as duas primeiras. | github.com/Rifalaliansyah/2d-animation-skill |
| awesome-claude-video-skills | Catálogo de 803 repositórios de vídeo para agentes, cada um com nota de segurança (AgentSkillsHub). Testou 16 de ponta a ponta. | Grátis | SIM, como mapa para achar mais coisa. Pódio deles: explainroo, onetake e remotion-dev/skills. | github.com/zhuyansen/awesome-claude-video-skills |

### Revisão de segurança (lido, não rodado)
- claude-talking-avatar: o setup.sh baixa Node (nodejs.org, confere checksum), Rhubarb 1.14.0 (GitHub, confere checksum) e roda npm install no remotion/. Não pede chave. Não achei rm -rf nem "curl | sh". Risco baixo. Mesmo assim, ele instala programas no sistema, então só roda com OK do Diogo.
- claude-2D-animation: openrouter.py manda pedidos pagos para openrouter.ai com OPENROUTER_API_KEY e para num teto de gasto. Tirando esse script, é Python local (opencv, numpy, pillow). Risco baixo, mas o script de imagem custa dinheiro e fica DESLIGADO.
- remotion-dev/skills: a maior parte é texto e exemplos em TS. Os scripts são de manutenção do próprio repositório. Risco baixo.
- explainer-video: os adaptadores de imagem e som chamam serviços externos (podem ser pagos). Risco médio por custo.

## Programas e bibliotecas (não são skills)

| Ferramenta | O que faz | Custo | Serve? |
| --- | --- | --- | --- |
| Rhubarb Lip Sync | Lê o áudio e diz qual forma de boca (A a H, mais X) usar em cada instante. É o padrão em animação 2D. | Grátis, código aberto | SIM, a peça que falta para a boca bater com a fala. |
| Remotion | Vídeo feito em código React. Já está no nosso projeto (legendas). | Grátis para nós | SIM |
| Blender + blender-mcp | Liga o Claude ao Blender: monta cena 3D, luz, câmera e animação por comandos. | Grátis | Talvez, para peças 3D mais bonitas. O Blender precisa estar aberto num computador. |
| Blender Grease Pencil | Desenho 2D dentro do Blender, com ossos. | Grátis | Talvez |
| Rive | Animação 2D com ossos e "state machine", exporta para web e app. | Plano grátis com limite | Pouco. É mais para app e web. |
| Spine | Animação 2D com ossos, padrão de jogos. | Pago | Não (custa dinheiro) |
| Synfig / OpenToonz | Animação 2D com ossos e vetores, programas de desktop. | Grátis | Pouco: é trabalho manual de animador. |
| Motion Canvas / Manim | Animação por código (Manim é a dos vídeos de matemática). | Grátis | Talvez, para diagramas que explicam a peça. |
| Lottie | Formato leve de animação vetorial (After Effects ou Rive). | Grátis | Pouco |

## As 3 melhores para nós
1. Rhubarb Lip Sync com as formas de boca do personagem. Resolve a queixa "boca sem relação com a narração". A gente gera a voz, o Rhubarb diz a boca de cada quadro e a boca certa vai por cima.
2. Método do claude-talking-avatar: personagem 2D em camada transparente, boca medida na linha dos lábios, pose trocada quando um trecho é dito ("parafuso" = aponta para a peça) e escala que muda (gigante no gancho, pequeno perto da peça). Encaixa direto nos nossos vídeos 3D.
3. Regras de atuação do claude-2D-animation: pose segurada, antecipação antes do gesto, quadros intermediários, exagero e piscadas. Tira o "travado" e o "slide show".

## Skills que parecem seguras para o Diogo decidir instalar
- claude-talking-avatar: risco baixo. Instala Node, Rhubarb e os pacotes do Remotion, com checksum conferido. Precisa do OK antes do setup.
- remotion-dev/skills: risco baixo (texto e exemplos).
- claude-2D-animation: risco baixo, MAS o gerador de imagens usa uma chave paga (OpenRouter). Instalar só sem esse script ligado.

Fontes: páginas dos repositórios no GitHub citadas acima. Também: README do blender-mcp (ahujasid/blender-mcp), lista de rhubarb-lip-sync no GitHub e comparações de software 2D (alternativeto.net, slashdot.org).
