<div align="center">
<img src="docs/assets/banner.webp" alt="A palavra SWIMSUIT se desfaz em areia, fios verticais e letras pequenas" width="100%">
<h3>Areia, fios e letras por cima de qualquer vídeo.</h3>
<p>Solte um vídeo em cima de um arquivo. O resultado abre sozinho.</p>

<a href="https://github.com/opZywl/swimsuit/actions/workflows/tests.yml"><img src="https://img.shields.io/badge/Testes-Linux%20e%20Windows-d4d4d8?style=flat-square&labelColor=110f10" alt="Testes no Linux e no Windows"></a>
<img src="https://img.shields.io/badge/Python-3.10%2B-d4d4d8?style=flat-square&labelColor=110f10" alt="Python 3.10 ou mais novo">
<img src="https://img.shields.io/badge/Windows-um%20clique-d4d4d8?style=flat-square&labelColor=110f10" alt="Windows, um clique">
<a href="docs/pt-BR/LICENSE.md"><img src="https://img.shields.io/badge/Licen%C3%A7a-Todos%20os%20direitos%20reservados-d4d4d8?style=flat-square&labelColor=110f10" alt="Licença: todos os direitos reservados"></a>

Read in <a href="README.md">English</a>
</div>

## Demonstração
<p align="center">
<img src="docs/assets/demo.webp" alt="À esquerda, uma modelo anda até a câmera sob luz listrada. À direita, o mesmo vídeo se desfaz em areia, fios e letras" width="100%">
</p>

<p align="center"><sub>À esquerda, o vídeo original. À direita, o que o programa fez com ele, sem edição depois.</sub></p>

| 1. O seu vídeo | 2. Areia e fios | 3. Letras |
|:---:|:---:|:---:|
| <img src="docs/assets/step-video.webp" alt="Quadro original: a modelo olha para baixo sob luz listrada" width="260"> | <img src="docs/assets/step-sand.webp" alt="O mesmo quadro transformado em grãos, com fios verticais" width="260"> | <img src="docs/assets/step-letters.webp" alt="O mesmo quadro desenhado com letras brancas no fundo preto" width="260"> |

O resultado fica na imagem 2 a maior parte do tempo. De vez em quando ele corta para as letras, para o vídeo limpo ou para um trecho que trava, volta ou treme. Cada corte tem um bipe curto.

## Como usar
Você precisa do Windows e do [Python 3.10 ou mais novo](https://www.python.org/downloads/). Ao instalar o Python, marque *Add python.exe to PATH*.

1. Baixe o projeto (**Code > Download ZIP**) e extraia, ou rode `git clone https://github.com/opZywl/swimsuit.git`.
2. Dê dois cliques em `run.cmd` para ver o efeito no vídeo de exemplo.
3. Arraste o seu vídeo e solte em cima do `run.cmd`.

O resultado abre no Chrome e fica na pasta `results`. Um resultado novo nunca apaga outro.

<p align="center">
<img src="docs/assets/terminal.svg" alt="A janela do run.cmd: 600 de 600 quadros, pronto em 33 segundos, salvo na pasta results" width="100%">
</p>

A primeira vez prepara tudo sozinha, até o FFmpeg, e leva cerca de um minuto. Depois disso, 20 segundos de resultado levam de 30 a 50 segundos em um notebook comum.

Funciona com vídeo em pé ou deitado, vídeo de celular, GIF e foto. Vídeo curto se repete até o fim.

## Exemplos
A pasta `examples` tem dois clipes e uma batida, todos desenhados por código. Para digitar os comandos abaixo, clique com o botão direito dentro da pasta do projeto e escolha *Abrir no Terminal*. Este faz os três exemplos de uma vez:

```bat
.\run.cmd examples
```

### Vídeo sem pessoa
Sem pele na imagem, as letras seguem os contornos.

<p align="center">
<img src="docs/assets/example-shapes.webp" alt="Um cubo e uma bola sob luz listrada, antes e depois do efeito" width="100%">
</p>

```bat
.\run.cmd examples\shapes.mp4
```

### Um título ou um logo
<p align="center">
<img src="docs/assets/example-title.webp" alt="A palavra SWIMSUIT antes e depois do efeito" width="100%">
</p>

```bat
.\run.cmd examples\title.mp4
```

### Com música
A música toca no fundo, e o volume dela decide a força do efeito.

| Baixo | Médio | Alto |
|:---:|:---:|:---:|
| <img src="docs/assets/strength-quiet.webp" alt="Cubo e bola com pouca areia" width="260"> | <img src="docs/assets/strength-medium.webp" alt="Cubo e bola, com a bola começando a escorrer" width="260"> | <img src="docs/assets/strength-loud.webp" alt="Cubo e bola escorrendo atrás de muitos fios" width="260"> |

```bat
.\run.cmd examples\shapes.mp4 --music examples\beat.mp3
```

### Letras na pele ou nos contornos
| O seu vídeo | `--target skin` | `--target edges` |
|:---:|:---:|:---:|
| <img src="docs/assets/letters-video.webp" alt="Quadro original da modelo" width="260"> | <img src="docs/assets/letters-skin.webp" alt="Letras só no rosto, no pescoço e nos braços" width="260"> | <img src="docs/assets/letters-edges.webp" alt="Letras no contorno do corpo e nas listras de luz" width="260"> |

Se você não escolher, o programa procura pele primeiro e usa os contornos quando não acha.

## Opções
Escreva depois do nome do vídeo: `.\run.cmd praia.mp4 --seconds 30 --music musica.mp3`

| Opção | O que muda | Padrão |
|:--|:--|:--|
| `--seconds 30` | Duração do resultado | A do vídeo, com no mínimo 20 |
| `--music musica.mp3` | Música de fundo, que também decide a força. Para manter o som do seu vídeo, use o próprio vídeo aqui | Só os bipes |
| `--size 1080` | Lado menor da imagem, em pixels. Vídeo pequeno nunca é aumentado | `720` |
| `--target edges` | Onde ficam as letras: `skin` (pele) ou `edges` (contornos) | `auto` |
| `--seed 7` | Repete um resultado. O número aparece no fim de cada vez | Sorteio novo |
| `--output pasta/nome.mp4` | Onde salvar | Pasta `results` |

| Comando | O que faz |
|:--|:--|
| `.\run.cmd` | Efeito no vídeo de exemplo |
| `.\run.cmd a.mp4 b.mp4` | Efeito em um ou mais vídeos |
| `.\run.cmd examples` | Faz os três exemplos |
| `.\run.cmd original` | Junta o render do TouchDesigner com as letras do Processing |
| `.\run.cmd touchdesigner` | Abre o projeto do TouchDesigner |
| `.\run.cmd processing` | Prepara o vídeo e abre o sketch do Processing |
| `.\run.cmd test` | Roda os testes |
| `.\run.cmd --help` | Mostra a ajuda |

## Como funciona
```mermaid
flowchart LR
  A[O seu vídeo] --> B[Areia, escorrido<br>e fios]
  A --> C[Letras]
  A --> D[Limpo, trava,<br>volta e treme]
  M[Música, opcional] -- volume --> B
  B --> E[Cortes sorteados]
  C --> E
  D --> E
  E -- um bipe por corte --> F[Vídeo em results]
```

Estes são os cortes reais de um resultado de 10 segundos, com `--seed 3`:

<p align="center">
<img src="docs/assets/timeline.pt-BR.svg" alt="Linha do tempo de 10 segundos: qual imagem aparece em cada momento, com um bipe em cada corte" width="100%">
</p>

- **Areia:** cada pixel troca de lugar com um vizinho sorteado. Área lisa continua igual, então o grão aparece nos contornos. Manchas mais fortes passeiam pela imagem.
- **Escorrido:** colunas estreitas descem em medidas diferentes, e a imagem pinga.
- **Fios:** linhas cinzas crescem do topo, a cada 20 pixels, e voltam a subir.
- **Letras:** a imagem vira uma grade, e cada quadradinho com tom de pele recebe um caractere sorteado. Com menos de 2% de pele, valem os quadradinhos dos contornos.
- **Cortes:** duram de 0,1 a 0,8 segundo, com 0,3 a 1 segundo entre eles. Quase metade mostra letras.
- **Bipe:** uma nota de 293,68 Hz, um ré, por um décimo de segundo.

## TouchDesigner e Processing
O `run.cmd` faz o efeito inteiro sem nenhum dos dois. Este caminho serve para mexer no projeto do TouchDesigner ou no sketch do Processing.

1. **TouchDesigner.** Rode `.\run.cmd touchdesigner`. Confira se a entrada aponta para o `input.mp4` desta pasta e exporte como `output.mp4`, também nesta pasta.
2. **Processing.** Rode `.\run.cmd processing`. Dentro dele, instale a biblioteca Video em *Sketch > Import Library > Manage Libraries* e aperte o play. O sketch salva 500 quadros em `ascii/frames` e fecha sozinho.
3. **Junção.** Rode `.\run.cmd original`. Ele acha o render e os quadros mais novos, acerta o tamanho e o tempo, e coloca os cortes e os bipes.

Não há comando do FFmpeg para digitar nem tamanho para converter. Se você ainda não exportou nada, ele usa os renders que já vêm no projeto. Para outro vídeo no Processing, rode `.\run.cmd processing meu-video.mp4`.

## Desenvolvimento
```text
run.cmd           prepara e abre tudo
swimsuit.py       comando principal
combine.py        junta os renders do TouchDesigner e do Processing
glitch/           o efeito: areia, fios, letras, cortes, som e vídeo
input.mp4         vídeo de exemplo
swimsuit.toe      projeto do TouchDesigner
ascii/            sketch do Processing e o vídeo dele já pronto
renders/          render do TouchDesigner já pronto
examples/         clipes de exemplo, a batida e o código que desenha tudo
tests/            testes
results/          os seus resultados, só no seu computador
```

Cada mudança no código roda [este workflow](.github/workflows/tests.yml), que também roda sozinho no dia 2 de cada mês: os testes no Linux, com o Python mais antigo e o mais novo aceitos, e o `run.cmd` inteiro em um Windows limpo. Os vídeos feitos lá ficam anexados por 7 dias.

Para desenhar os clipes de exemplo de novo, use `.venv\Scripts\python.exe examples\make.py`.

## Se algo não funcionar
- **Falta o Python:** instale de novo e marque *Add python.exe to PATH*.
- **Não consegui instalar os pacotes:** confira a internet e rode de novo.
- **Não consegui ler este arquivo como vídeo:** o arquivo está quebrado ou não é um vídeo. Tente abrir no Chrome.
- **Quase não aparecem letras:** use `--target edges`.
- **Está demorando:** use `--size 540` ou diminua o `--seconds`.

Não resolveu, ou tem uma ideia? Abra uma [issue](https://github.com/opZywl/swimsuit/issues/new/choose). Para mexer no código, veja [como contribuir](docs/pt-BR/CONTRIBUTING.md).

## Licença
Copyright © 2026 Lucas Lima (Zywl). **Todos os direitos reservados.**

Você pode baixar o Swimsuit, usar de graça e publicar ou vender os vídeos que fizer, desde que tenha o direito de usar as filmagens e as músicas. Não pode publicar, vender nem reaproveitar o projeto, ou qualquer parte dele, sem permissão por escrito. Leia a [licença completa](docs/pt-BR/LICENSE.md).

A fonte Space Mono e os pacotes que o `run.cmd` baixa mantêm as próprias licenças: veja os [avisos de terceiros](THIRD_PARTY_NOTICES.md).

<p align="center">
<sub>Feito por <a href="https://lucas-lima.xyz">Lucas Lima (Zywl)</a> · <a href="https://github.com/opZywl">@opZywl</a></sub>
</p>
