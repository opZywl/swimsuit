[![EN](https://img.shields.io/badge/lang-EN-blue)](../../CONTRIBUTING.md) [![PT-BR](https://img.shields.io/badge/lang-PT--BR-green)](CONTRIBUTING.md)

# Como contribuir

Obrigado pelo interesse no Swimsuit! Bugs, ideias e pull requests são bem-vindos.

## Antes de começar

- **Encontrou um problema ou tem uma ideia?** Abra uma [issue](https://github.com/opZywl/swimsuit/issues/new/choose) usando um dos modelos.
- **Encontrou uma falha de segurança?** Não abra issue pública. Veja a [política de segurança](SECURITY.md).
- Issues e pull requests podem ser escritos em português ou em inglês.
- Ao participar, você concorda com o [código de conduta](CODE_OF_CONDUCT.md).
- O Swimsuit não é código aberto: todos os direitos são reservados. Você pode mudar o código para preparar um pull request. O que você enviar continua sendo seu, mas o dono pode usar, modificar, publicar e vender como parte do Swimsuit. Veja a seção 3 da [licença](LICENSE.md).

## Preparando o ambiente

Você vai precisar de Windows 10 ou 11, [Git](https://git-scm.com/download/win), [Python 3.10](https://www.python.org/downloads/) ou mais novo e Google Chrome.

```bat
git clone https://github.com/opZywl/swimsuit.git
cd swimsuit
.\run.cmd
```

A primeira vez cria a pasta `.venv`, instala os pacotes e faz o efeito no vídeo de exemplo. O que há em cada pasta está no [README](../../README.pt-BR.md#desenvolvimento).

## Fazendo uma mudança

1. Faça um fork do repositório e crie uma branch a partir da `main`.
2. Faça a mudança e rode `.\run.cmd test`.
3. Se a mudança afeta a imagem ou o som, rode também `.\run.cmd examples` e veja os três resultados. Use o mesmo `--seed` antes e depois para comparar.
4. Faça commits no formato `tipo: (escopo) descrição`, por exemplo `fix: (video) mantem as cores de clipes antigos`.
5. Abra o pull request preenchendo o modelo. Os testes precisam passar antes do merge.

## Convenções do projeto

- Os textos da janela são em português do Brasil, com acentos. Nomes no código em inglês.
- README e estes documentos nos dois idiomas, inglês e português do Brasil.
- Sem comentários no código.
- Um pacote novo precisa de um bom motivo: converse em uma issue antes.
- Só envie vídeos, imagens e músicas que fazem parte da mudança, e só se você fez ou tem o direito de enviar.
- Nunca envie os vídeos que usou para testar, a pasta `results` nem o `ascii/data/input.mp4` modificado.
