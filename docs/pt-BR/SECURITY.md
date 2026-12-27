[![EN](https://img.shields.io/badge/lang-EN-blue)](../../SECURITY.md) [![PT-BR](https://img.shields.io/badge/lang-PT--BR-green)](SECURITY.md)

# Política de segurança

## Versões com suporte

Só a branch `main` recebe correções de segurança.

## Como relatar uma vulnerabilidade

Não abra issue pública. Use um destes canais privados:

- o botão **Report a vulnerability** na aba [Security](https://github.com/opZywl/swimsuit/security/advisories/new) do repositório;
- ou o e-mail contato@lucas-lima.dev.

Inclua o que acontece, como reproduzir e qual o impacto. O relato é analisado o quanto antes, e você recebe retorno sobre a correção.

## O que o Swimsuit faz no seu computador

- **Os seus vídeos ficam com você.** Tudo é feito no seu computador, e nada é enviado para lugar nenhum. O Swimsuit não coleta dados.
- **Internet:** ela só é usada para baixar os pacotes do PyPI para a pasta `.venv`, na primeira vez e quando a lista de pacotes muda. Abrir o resultado ou uma página de download usa o seu Chrome.
- **Arquivos:** ele lê o vídeo e a música que você escolhe e grava na pasta `results` ou onde o `--output` disser. Um resultado que já existe nunca é apagado. Só o `.\run.cmd processing meu-video.mp4` muda um arquivo do projeto: ele põe uma cópia do seu vídeo, sem som, no lugar do `ascii/data/input.mp4`.
- **Permissões:** ele nunca pede acesso de administrador.

## Use com segurança

- Quem lê os vídeos e as músicas são o FFmpeg e o OpenCV. Não abra arquivos de quem você não confia.
- Os pacotes ficam na versão em que foram instalados. Para pegar os mais novos, com as correções de segurança deles, apague a pasta `.venv` e rode de novo.
- Se o seu computador já tem o FFmpeg instalado, o Swimsuit usa esse. Atualize-o à parte.
- O `swimsuit.toe` e o `ascii.pde` são projetos que rodam código dentro do TouchDesigner e do Processing. Só abra as cópias deste repositório.

## Fora do escopo

- Ataques que dependem de um programa malicioso já rodando no seu computador.
- Falhas do Python, do FFmpeg, do TouchDesigner ou do Processing. Avise os próprios projetos.
