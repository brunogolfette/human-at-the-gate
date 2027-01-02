# Human at the Gate

**A sua IA trabalha sozinha. Quando a decisão é sua, ela para, mostra numa página o que você precisa para decidir, e espera.**

[English version](README.md) · [O guia](pt-BR/guide.md) · [O artigo](pt-BR/article.md) · [Fontes (em inglês)](SOURCES.md)

![O Gate: uma decisão, as opções e a que a IA recomenda](images/gate.pt-BR.png)

*A página que o kit monta para você. O projeto da foto é inventado.*

É uma pasta de arquivos simples. Ela entra no seu projeto, um novo ou um que você já tem, e a IA de programar que você já usa (Codex,
Claude Code, Gemini) passa a trabalhar assim:

- ela divide o trabalho em partes e faz a maior parte sozinha;
- quem não fez a parte confere;
- o que os outros vão ver, o que gasta dinheiro e o que não volta atrás esperam o seu sim;
- você responde numa linha, no chat, e os cliques ficam com a IA.

Sem conta e sem servidor. As ferramentas usam o Python e nada mais.

## Comece

Você precisa de um programa de IA que trabalhe dentro de uma pasta (o Codex, o Claude Code ou o Gemini, por exemplo) e do Python 3.10 ou mais novo.

O caminho é o mesmo para um projeto novo e para um que já existe.

1. Abra o seu programa de IA na pasta do seu projeto, e não numa acima dela. Para um projeto novo, crie uma pasta vazia.
2. Cole:

   ```
   Baixe https://github.com/brunogolfette/human-at-the-gate (git clone ou o zip) numa pasta fora desta. Antes de abrir qualquer coisa aqui, leia o INSTALL.md, que está dentro da pasta kit/ dele. Depois ponha o kit neste projeto. Me mostre antes o que vai mudar, e espere o meu sim.
   ```

   Se a sua IA não puder baixar, baixe você o zip, abra em qualquer lugar fora do projeto e diga à IA onde ele está.
3. Depois do seu sim, abra uma conversa nova na mesma pasta e escreva: **"Leia o AGENTS.md e comece."**

O que muda no seu projeto: uma pasta nova, `hatg/`, e algumas linhas no fim do `AGENTS.md` (e do `CLAUDE.md`, se você tiver um). Nada mais seu é tocado. A
instalação confere isso, roda os testes do seu projeto antes e depois se você disser como, e um comando tira o kit de novo. O que você decide na
conversa fica registrado nas suas palavras, e fora do git, a menos que você diga sim.

A IA faz uma pergunta: o que você quer ter no fim? Conte como contaria a um amigo, mesmo que esteja meio confuso. Ela diz o que
entendeu, divide em partes pequenas e, antes de construir, mostra uma página para você aprovar. Daí em diante você responde no
chat e acompanha tudo numa página só, a `hatg/gate.html`, que abre no navegador sem internet e se atualiza sozinha. O
[guia](pt-BR/guide.md) vai passo a passo, com dois exemplos: um aplicativo pequeno e uma pilha de burocracia.

O kit guarda tudo na sua pasta, mas o que a IA lê vai para a empresa dona daquela IA. Deixe de fora o que o trabalho não
precisa. E deixe ligadas as perguntas do seu programa de IA antes de cada comando: o portão guarda o registro do que você aprovou, e
[não impede a IA de rodar um comando](pt-BR/guide.md#o-que-o-portão-não-faz), nem de escrever uma resposta que você não deu. O que ele
faz é mostrar cada resposta registrada como sua (os primeiros 300 caracteres).

Pôr o kit num projeto que já existe é novidade desta versão. A única instalação que conhecemos foi feita à mão, com a 0.9.1, e levou quase 5 horas. Nós testamos o
caminho novo em três projetos inventados, no Linux, e ninguém mediu o tempo de uma pessoa. Trabalhe numa cópia ou num ramo.

## O que sabemos até agora

| | |
|---|---|
| Corridas registradas, kits 0.1 a 0.7 | 15, com 82 chamadas ao portão (mediana de 5 por corrida) |
| Esta versão, a 0.10 | nova, e nenhuma pessoa usou ainda. Tem um caminho para um projeto que já existe, e só os testes do próprio kit: nenhuma corrida foi feita com ela, e ela não foi posta num projeto de verdade ([o que mudou, em inglês](kit/CHANGES.md)) |
| A versão anterior, a 0.9.3 | nenhuma pessoa usou. Conserta três coisas que uma pessoa achou ao instalar a 0.9.1 num projeto que já existia |
| Antes dela, a 0.9.2 | nenhuma pessoa usou. Passou por três corridas simuladas, cada uma com um modelo Claude diferente no trabalho e outra IA no papel da pessoa: duas entregaram, a do modelo menor não ([os detalhes, em inglês](runs/README.md#kit-092-on-24-december-three-simulated-runs)). Um teste de fora achou quatro coisas na 0.9.1: a 0.9.2 conserta três e põe a quarta à vista, uma resposta inventada pela IA |
| E a 0.9.1 | IAs no papel da pessoa: 6 projetos começados, e um script pequeno levado até o fim. Duas IAs que não a escreveram revisaram, e nós consertamos o que elas acharam. Nenhuma pessoa levou um projeto até o fim com ela ([os detalhes, em inglês](runs/README.md#kit-091-on-20-december)) |
| Corridas com a 0.9 | 2, o mesmo aplicativo pequeno com duas IAs. No Gemini foi do começo ao fim, e o autor aceitou. No Codex a página foi entregue e uma parte ficou de fora, depois de três tentativas que falharam: a IA parou e perguntou |
| Para onde foi o relógio nessas duas | 217 de 272 minutos, e 181 de 281, esperando uma resposta |
| Minutos de atenção de uma pessoa | não medido |
| Gente de fora que já usou o kit | uma pessoa, a 0.9. Travou na primeira conversa, e a 0.9.1 nasceu disso. Outra pessoa testou a 0.9.1 com uma IA nos dois papéis: conta como teste, não como uma pessoa usando. A instalação da 0.9.1 num projeto que já existia (quase 5 horas) também não entra nesta conta: quem vai usar ainda não usou |

É uma pessoa, nos projetos dela, com uma IA respondendo a muitas das chamadas no lugar dela. Não há comparação com
trabalhar sem o kit. O achado que vale ler primeiro: uma vez um agente aprovou o próprio trabalho no portão, e todas as
conferências que tínhamos passaram. [O artigo](pt-BR/article.md#o-que-15-corridas-mostraram) conta essa história e o que
mudamos. Em [`runs/`](runs/README.md) está a tabela, corrida por corrida (em inglês).

## O que tem aqui

| Pasta ou arquivo | O que tem |
|---|---|
| [`kit/`](kit/) | o kit, versão 0.10 (em inglês; a IA fala a sua língua). O `INSTALL.md` é a porta de entrada |
| [`pt-BR/guide.md`](pt-BR/guide.md) | como usar, passo a passo |
| [`pt-BR/article.md`](pt-BR/article.md) | o que é o portão, de quem são as ideias, o que há de novo e o que deu errado |
| [`SOURCES.md`](SOURCES.md) | de onde vem cada número e quanto de cada fonte foi lido |
| [`runs/`](runs/README.md) | as medidas das nossas corridas e o formulário para a sua |
| [`SECURITY.md`](SECURITY.md) | o que o kit protege, o que não protege e como contar um problema em particular (em inglês) |

## Ajude

O mais útil que você pode mandar é uma corrida: use o kit em algo seu e conte onde travou. O formulário está em
[`runs/`](runs/README.md). Boas primeiras tarefas: a página na sua língua (um bloco em `kit/tools/page/words.json`; o italiano e o
espanhol estão abertos) e um papel que fez falta no seu projeto. O resto está em [`CONTRIBUTING.md`](CONTRIBUTING.md).

Se citamos o seu trabalho de forma errada, abra uma issue. Corrigimos isso primeiro.

## De quem são estas ideias

Quase tudo aqui já existia: o stage-gate (Cooper), a autonomia conquistada com evidência (GitLab, AWS), os níveis de
autonomia de Feng, McDonald e Zhang, a gestão de mudanças (ITIL 4), o teste antes do código (Beck), a atenção das pessoas
como o recurso escasso (Simon) que precisa ser contado (Goo, Jo e Kim) e as pessoas e as ferramentas que melhoram
juntas (Engelbart). O artigo diz o que veio de cada um e o pouco que se acrescenta.

## Licença

O kit e todo o código: [MIT](LICENSE). Os textos e as imagens: [CC BY 4.0](LICENSE-docs.md). Feito por Bruno Golfette, com ajuda de IA.
