<div align="center">

# Swimsuit

**Areia, fios e letras por cima de qualquer vídeo, com um clique.**

<img src="docs/demo.webp" width="728" alt="À esquerda, o vídeo original de uma modelo andando. À direita, o mesmo vídeo com areia, fios e letras.">

[Como usar](#como-usar) · [O efeito](#o-efeito) · [Comandos](#comandos) · [Opções](#opções) · [TouchDesigner e Processing](#touchdesigner-e-processing) · [Pastas](#pastas) · [Problemas comuns](#problemas-comuns)

</div>

## Como usar

1. Dê dois cliques em `run.cmd` para ver o efeito no vídeo de exemplo.
2. Para usar o seu vídeo, arraste o arquivo e solte em cima do `run.cmd`.

O resultado abre no Chrome e fica salvo na pasta `results`. Nenhum resultado apaga outro.

Na primeira vez, o `run.cmd` instala sozinho o que falta. Você só precisa ter o [Python](https://www.python.org/downloads/) 3.10 ou mais novo. Um resultado de 20 segundos leva cerca de 35 segundos em um notebook comum.

Funciona com vídeo em pé ou deitado, vídeo de celular, GIF e foto.

## O efeito

| Vídeo | Areia e fios | Letras |
| :---: | :---: | :---: |
| <img src="docs/video.webp" width="240" alt="Quadro do vídeo original, com a modelo de olhos baixos"> | <img src="docs/areia.webp" width="240" alt="O mesmo quadro desfeito em areia, com fios verticais"> | <img src="docs/letras.webp" width="240" alt="O mesmo quadro desenhado com letras brancas no fundo preto"> |
| O arquivo que você escolheu | Os contornos viram grãos, a imagem escorre e fios descem do topo | Letras brancas aparecem onde há pele. Sem pele na imagem, elas seguem os contornos |

O vídeo segue na versão de areia. A cada instante sorteado, ele corta para as letras, para a imagem limpa ou para um trecho que trava, volta ou treme. Cada corte toca um bipe curto.

Os cortes duram de 0,1 a 0,8 segundo, com 0,3 a 1 segundo entre eles. O sorteio muda a cada vez, e o programa mostra o número da semente no fim. Com `--seed` e esse número, o mesmo sorteio se repete.

## Comandos

| Comando | O que faz |
| --- | --- |
| `run.cmd` | Faz o efeito no vídeo de exemplo |
| `run.cmd meu-video.mp4` | Faz o efeito no seu vídeo. Aceita vários de uma vez |
| `run.cmd original` | Junta o render do TouchDesigner com as letras do Processing |
| `run.cmd touchdesigner` | Abre o projeto do TouchDesigner |
| `run.cmd processing` | Prepara o vídeo e abre o sketch do Processing |
| `run.cmd test` | Roda os testes |
| `run.cmd --help` | Mostra a ajuda |

## Opções

Escreva depois do nome do vídeo. Exemplo: `run.cmd praia.mp4 --seconds 30 --music musica.mp3`

| Opção | O que muda | Padrão |
| --- | --- | --- |
| `--seconds 30` | Duração do resultado. Vídeo curto se repete até o fim | A do vídeo, com no mínimo 20 |
| `--music musica.mp3` | Toca uma música no fundo, e o volume dela comanda a força do efeito. Para manter o som do vídeo, use o próprio vídeo aqui | Só os bipes |
| `--size 1080` | Lado menor da imagem, em pixels. Nunca aumenta um vídeo pequeno | 720 |
| `--seed 7` | Repete um sorteio | Sorteio novo |
| `--target edges` | Onde ficam as letras: `skin` na pele, `edges` nos contornos | `auto` |
| `--output pasta/nome.mp4` | Onde salvar | Pasta `results` |

## TouchDesigner e Processing

O `run.cmd` já faz o efeito inteiro sem nenhum dos dois. Este caminho serve para mexer no projeto original.

1. **TouchDesigner.** Rode `run.cmd touchdesigner`. Confira se a entrada aponta para o `input.mp4` desta pasta e exporte como `output.mp4`, também nesta pasta.
2. **Processing.** Rode `run.cmd processing`. Dentro dele, instale a biblioteca Video em *Sketch > Import Library > Manage Libraries* e aperte o play. O sketch salva 500 quadros em `ascii/frames` e fecha sozinho.
3. **Junção.** Rode `run.cmd original`. Ele acha o render e os quadros mais novos, acerta o tamanho e o tempo, e coloca os cortes e os bipes.

Não é preciso rodar o FFmpeg na mão nem converter tamanho. Se você ainda não exportou nada, a junção usa os renders prontos que já vêm no projeto.

Para usar outro vídeo no Processing, rode `run.cmd processing meu-video.mp4`.

## Pastas

```text
run.cmd              abre tudo
swimsuit.py          comando principal
combine.py           junção dos renders do TouchDesigner e do Processing
glitch/              o efeito: areia, fios, letras, cortes, som e vídeo
input.mp4            vídeo de exemplo
swimsuit.toe         projeto do TouchDesigner
ascii/               sketch do Processing e o vídeo de letras já pronto
renders/             render do TouchDesigner já pronto
tests/               testes
results/             os seus resultados, só no seu computador
```

O render completo do TouchDesigner (`output.mov`, 1,2 GB) e os quadros do Processing não vão para o GitHub, por causa do tamanho.

## Problemas comuns

| O que aparece | O que fazer |
| --- | --- |
| Falta o Python | Instale pelo site e marque *Add python.exe to PATH* |
| Não consegui instalar os pacotes | Confira a internet e rode de novo |
| Não consegui ler este arquivo como vídeo | O arquivo está quebrado ou não é um vídeo. Tente abrir no Chrome |
| As letras quase não aparecem | Use `--target edges` |
| Está demorando | Use `--size 540` ou diminua `--seconds` |

---

<div align="center">

Projeto de **Lucas Lima (Zywl)** · [lucas-lima.xyz](https://lucas-lima.xyz)

</div>
