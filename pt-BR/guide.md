# Human at the Gate: o guia

**Para o kit 0.10** · dezembro de 2026 · [English version](../en/guide.md) · [O artigo](article.md)

Este guia mostra como usar o kit, passo a passo, com dois exemplos: um aplicativo pequeno e uma pilha de burocracias.
Você não precisa programar para acompanhar.

## Em um minuto

Você tem uma IA que sabe trabalhar dentro de uma pasta do seu computador, como o Codex, o Claude Code ou o Gemini. O kit
é uma pasta de arquivos simples que diz a essa IA como trabalhar com você:

- Ela divide o trabalho em partes e faz a maior parte sozinha.
- Quem não fez uma parte confere.
- Quando a decisão é sua, ela para, mostra numa página só o que você precisa saber, e espera.
- A regra: nada que não tem volta (publicar, apagar, pagar, enviar) sem o seu sim.

Três palavras bastam para acompanhar tudo:

- **O percurso** é o caminho do seu projeto. Cada bolinha dele é algo que você decidiu ou algo que ficou pronto.
- **O Gate** é o portão, o lugar onde você decide. No chat você conversa, pergunta e aprende. No Gate você diz sim ou
  não.
- **O estado** é o mínimo que você precisa saber agora para decidir o próximo passo, sem precisar reler tudo.

## Antes de qualquer ferramenta: três exercícios

Levam poucos minutos e já mudam o jeito de trabalhar com uma IA.

1. **A lista do que não tem volta.** Escreva o que, no seu trabalho, não volta atrás: enviar para um cliente, apagar um
   arquivo, publicar, pagar. Essa lista é o seu primeiro portão.
2. **As dez últimas.** Pegue as dez últimas coisas que você aprovou. Marque cada uma: **A** se é fácil de desfazer e
   fácil de conferir; **B** se outra pessoa vê ou se muda um dado; **C** se não tem volta, e mensagem mandada não tem.
   As que são A podiam seguir sem você.
3. **O pedido de um minuto.** Escolha uma B. O que teria de vir junto com o pedido para você decidir em um minuto?
   Escreva, e peça que o próximo venha assim.

## Comece em três passos

**Você precisa de:** um programa de IA que trabalhe dentro de uma pasta, o plano que você já paga e o Python 3.10 ou
mais novo no computador (as ferramentas do kit não usam mais nada). As versões anteriores do kit rodaram no Codex, no
Gemini e no Claude.

Os passos são os mesmos para um projeto novo e para um que já existe.

1. Abra o seu programa de IA na pasta do seu projeto, e só nela. Para um projeto novo, crie uma pasta vazia.
2. Cole: **"Baixe https://github.com/brunogolfette/human-at-the-gate (git clone ou o zip) numa pasta fora desta. Antes de abrir qualquer coisa aqui, leia o INSTALL.md, que está dentro da pasta kit/ dele. Depois ponha o kit neste projeto. Me mostre antes o que vai mudar, e espere
   o meu sim."** Se a sua IA não puder baixar, baixe você o zip, abra em qualquer lugar fora do projeto e diga à IA onde ele está.
3. Depois do seu sim, abra uma conversa nova na mesma pasta e escreva: **"Leia o AGENTS.md e comece."** O `AGENTS.md` é o arquivo que os programas de IA leem ao chegar; agora ele
   diz onde está o kit.

Se você já tem anotações ou arquivos de um projeto novo, ponha em `hatg/data/` antes de começar: essa pasta fica fora do git.

### O que ele faz num projeto que já existe

Antes de escrever qualquer coisa, a IA te mostra o que vai mudar, e pergunta. A lista inteira:

- **Uma pasta nova, `hatg/`,** com o kit, os seus ajustes e os registros do trabalho.
- **Algumas linhas no fim do `AGENTS.md`,** entre duas marcas, e uma no `CLAUDE.md`, se você tiver. Se você não tem `AGENTS.md`, ele é criado.
- **Mais nada.** O seu `README.md`, o seu `.gitignore`, o seu código e as suas decisões antigas ficam como estão, e as suas regras para a IA continuam valendo.

Ela para e te pergunta se há algo por salvar no git, se não há git, ou se outro arquivo pode fazer a IA não ler o `AGENTS.md`. Uma pergunta é sempre sua: **a nossa
conversa vai para o git?** Os registros guardam as suas palavras, e outras pessoas podem ver um repositório. A sugestão é não. Aí eles existem só naquela
pasta do seu computador. Abrir outro ramo não mexe neles; um `git clean` com `-x`, ou apagar a pasta, leva tudo para sempre. O `git stash -a`
tira os registros da pasta e os põe dentro do git, e o `git worktree remove` apaga os daquela pasta sem perguntar.

Depois de escrever, ela prova quatro coisas e te diz cada uma: os testes do seu projeto dão o mesmo resultado de antes, a página foi escrita e está pronta para abrir, só mudou o que foi dito, e desfazer devolve o
projeto. Se uma falhar, o projeto volta a ser o que era. "Não rodou" não é "passou": se ninguém disse como rodar os seus testes, é isso que aparece.

Para tirar um dia, peça à IA para desfazer o kit. Ela pergunta antes o que fazer com os registros.

Por enquanto, use no computador: no celular ainda não foi testado.

Um aviso antes de jogar arquivos lá dentro. O kit deixa tudo na sua pasta, mas o que a IA lê vai para a empresa que roda
essa IA. Não ponha número de documento, senha ou dado de outra pessoa se o trabalho não precisa disso.

## A primeira conversa

A IA se apresenta em duas linhas e faz uma pergunta só: **o que você quer ter no fim, e para quem é?** Conte como contaria a um
amigo. Pode ser uma frase, pode estar meio confuso. Se você ainda não sabe direito o que quer, diga isso: descobrir junto faz
parte do trabalho.

Na mesma mensagem ela diz até que horas trabalha hoje. Se quiser outra hora, é só dizer.

Depois da sua resposta, ela volta com quatro coisas:

1. **O que ela entendeu,** com as suas palavras. Se não for isso, corrija: é a correção mais barata do projeto inteiro.
2. **As partes pequenas** em que ela dividiria o trabalho, em ordem.
3. **Uma ou duas perguntas,** cada uma com o palpite dela. Se os palpites estão bons, "pode ir" basta.
4. **O link da sua página,** onde dá para acompanhar tudo.

Diga logo o que não pode acontecer: "nada na nuvem", "não paga nada por mim". O que vale para o projeto inteiro vira uma
**regra**. As suas regras aparecem na aba Gate, toda IA que trabalha ali recebe todas elas, e só você muda uma.

No alto da página fica **o objetivo**: até três frases com o que você vai ter no fim. Ele guia o projeto inteiro. Clique em "Está
certo", ou clique em "Corrigir" e diga o que está errado: a página escreve a mensagem, e você cola no chat. Você também pode mudar o
objetivo em qualquer outro dia.

## O que vamos construir

A IA lê a sua resposta e escreve uma página: o projeto numa frase, o problema, para quem é, o que entra, o que fica
fora, como vamos saber que deu certo e, no máximo, três perguntas para você.

Leia essa página devagar. Na nossa segunda corrida, a pessoa mudou quatro coisas aqui, antes de existir qualquer coisa.
Uma mudança neste ponto custa pouco. Procure três coisas:

- **Algo que você não pediu.** Tire.
- **"Todos", "todas", "100%".** Peça a lista fechada, item por item.
- **Como vamos saber que deu certo.** Tem de ser algo que você mesmo consiga ver ou contar.

Se está certa, diga "aprovo". Sem isso, a IA não constrói nada.

## O Gate, item por item

Quando a IA precisa de você, ela manda uma mensagem com o endereço de uma página, `gate.html`, que fica na pasta `hatg/` do seu projeto.
Abra com dois cliques. Funciona sem internet.

Cada coisa que espera por você é um item, e cada item se lê sozinho:

| Parte | O que ela diz |
|---|---|
| O título | a ação, começando pelo verbo ("Escolher como dividir o preço"), e embaixo quanto tempo leva e, se houver data, até quando |
| Em uma linha | exatamente o que fazer |
| As suas opções | o que muda em cada uma, com a recomendada marcada. Alguns itens têm perguntas no lugar, cada uma com o seu campo |
| Se você disser sim | o que acontece depois |
| Dá para voltar? | sim, e como; ou não |
| O que disse quem conferiu | quando alguém já conferiu o trabalho: o que achou, e o que **não** foi conferido |

Responda no chat, do seu jeito: "A", "pode ir", "gostei, mas troca a cor". Se preferir, marque a sua escolha na página, escreva
uma nota, clique em "Copiar a resposta" e cole no chat. O botão só copia. Nada acontece até você enviar.

A página se atualiza sozinha enquanto está aberta. Embaixo do que espera por você ficam as suas regras
e **"Registrado como dito por você"**: cada resposta que a IA registrou como sua, com as palavras do registro (os primeiros 300
caracteres), a hora e o que ela anotou. Uma resposta que deixou de valer continua lá, riscada; se outra entrou no lugar, você vê as duas juntas.
Quando o registro veio menos de dois minutos depois da pergunta, ele diz em quanto tempo: resposta rápida existe, e só você sabe se
aquela foi sua.

Quatro hábitos que ajudam:

1. **Ficou na dúvida? Volte ao chat.** "Antes de decidir o item 12, me explica com um exemplo." Perguntar não é decidir.
   A IA não grava a sua pergunta como resposta.
2. **Você pode discordar da recomendada.** Se você diz sim a ela sempre, pare e olhe um item de novo, com calma. Aprovar
   cada vez mais e conferir cada vez menos é o maior risco de trabalhar assim.
3. **Silêncio nunca é sim.** O que você não responde continua esperando.
4. **Só você responde.** Essa é a regra, e o kit não consegue garantir: uma IA pode escrever uma resposta que você não deu. Então olhe de
   vez em quando o "Registrado como dito por você". Se não disse uma delas, escreva "Pare. Eu não disse isso." A IA tem de marcá-la como
   inválida, e o item volta a esperar. Pergunte também o que já foi feito por causa dela.

**Se você usa o terminal,** dá também para guardar o seu próprio recibo: um arquivo fora da pasta do projeto, com uma linha para cada
resposta que você manda, e um comando que diz quais respostas registradas não estão nele. Quem roda é você, nunca a IA. Isso pega um
descuido. Uma IA que queira esconder algo pode mexer na ferramenta que compara, então uma conferência séria usa uma cópia do kit que a IA
nunca abre. Na pasta do projeto, para anotar e para comparar:

```
python tools/receipt.py --file ../my-receipts.jsonl --message "<o que você mandou>"
python tools/check.py person --receipts ../my-receipts.jsonl
```

Se duas perguntas esperavam e você respondeu só a uma, ponha o número dela na linha (`--answers 12`, o número que aparece ao lado, na
página): sem ele, a mesma frase registrada para as duas passa. O resto está no `README.md` do kit, em "Your own receipt" (em inglês). Se você nunca abre o terminal, o que te protege é olhar o Gate.

## As outras abas, e como mudar as telas

A página tem cinco abas:

- **Percurso:** em cima o que vem, depois o que espera por você e, embaixo, tudo o que já aconteceu, do mais novo ao mais
  velho.
- **Gate:** o que espera por você.
- **A sua IA:** quem faz o quê, o que ela pode fazer sozinha, quanto custou até aqui e como mudar estas telas. Se falta
  alguém para o seu caso (quem confere a lei, quem lê os números), peça no chat, e a IA cria esse papel com você.
- **Relatórios:** o que ficou pronto, as suas decisões, quanto custou.
- **Como funciona:** o que é um estado, como o trabalho se organiza, o que é o Gate.

No alto, sempre à vista, fica **"O objetivo (o que eu entendi)"**: o que o projeto vai entregar no fim, do jeito que a
IA entendeu você. Leia de vez em quando. Se está errado, tudo o que vem embaixo também está. Diga no chat, ou clique em
"Corrigir" e cole no chat o que a página escrever. Se você mudou de ideia, mude o objetivo: ele é seu.

A página é sua para mudar. Peça no chat: "mostra só o que espera por mim", "põe as datas numa lista", "não entendi esta
palavra". Um dos papéis da IA é perceber quando a tela não está ajudando e propor uma mudança. Mudar a tela não aprova
nada do projeto.

## Como fica um projeto que terminou

![O percurso de um projeto que terminou, com o mais novo em cima: o pedido, a decisão do que construir, a entrega pronta, a decisão de aceitar, o fim](../images/finished-run-path.pt-BR.png)

*Leia de baixo para cima: o pedido, a decisão do que construir, a entrega pronta, a decisão de aceitar, o fim.*

Um script que soma os gastos do mês, com uma IA no papel da pessoa e dados inventados: 3 chamadas e 19 minutos no relógio, 6 deles
esperando. Depois disso o kit passou por duas revisões e foi corrigido; esta é a versão de antes. [O artigo](article.md#um-projeto-inteiro) mostra também o Gate desse
projeto, e diz em uma linha o que é cada coisa da página.

## Parar e voltar

A IA para na hora que você disse. Para parar antes, escreva "pare por hoje". Para voltar, abra o programa na mesma pasta
e escreva **"Leia o AGENTS.md e retome."** Os seus limites da última vez continuam valendo. Está tudo nos arquivos,
então uma conversa nova, ou outra IA, segue de onde você parou.

**E num projeto longo?** A conversa pode ficar grande e ser cortada ou resumida pelo programa; o projeto não depende dela. A IA
lê sempre a mesma quantidade para continuar (o estado, as suas regras, as últimas decisões) e procura no histórico só o que
precisa. Quando a conversa ficar longa, abra uma nova e escreva a frase de retomar: você não repete nada.

## Exemplo 1: um painel com o custo de cada projeto

*Todos os dados deste exemplo são inventados.*

A Ana paga dois planos de IA e a hospedagem de um aplicativo. Ela tem três projetos e não sabe dizer quanto custa cada
um. Ela põe na pasta uma tabela pequena, com uma linha por trabalho que uma IA fez para ela:

| Dia | Projeto | IA | Papel | Tokens (mil) | Minutos |
|---|---|---|---|---|---|
| 2/11 | App do jardim | Um | quem constrói | 120 | 35 |
| 3/11 | App do jardim | Um | quem confere | 40 | 10 |
| 4/11 | Boletim | Dois | quem escreve | 60 | 20 |
| 5/11 | Notas da tese | Um | quem lê | | 15 |
| 10/11 | App do jardim | Dois | quem constrói | 90 | 30 |

E as contas do mês: plano Um, 20; plano Dois, 20; hospedagem do app do jardim, 7.

**O que ela escreve.** "Quero uma página que abre com dois cliques, sem internet, e mostra os tokens, os minutos e o
dinheiro de cada projeto. Toda semana entram linhas novas e eu não quero mexer em arquivo nenhum à mão. O que não foi
medido tem de aparecer como não medido."

**O objetivo, no alto da página dela.** "Uma página que diz quanto cada projeto custa à Ana, que ela abre com dois
cliques, e que diz 'não medido' onde ninguém mediu." Ela clica em "Está certo".

**O que vamos construir.** A página vem com duas entregas (a tabela por projeto; o dinheiro) e uma pergunta para ela:
"como dividir o preço de um plano entre os projetos que usaram?" Ela tira uma tela de login que ninguém tinha pedido.
Depois aprova.

**O primeiro item no Gate.**

> **Escolher como dividir o preço de um plano** · decidir: uns 2 min · até sexta
>
> **Em uma linha:** leia as opções e marque uma.
>
> **A · Pelos minutos (recomendada).** Toda linha tem minutos.
>
> **B · Pelos tokens.** Uma das cinco linhas não tem tokens, e esse projeto sairia de graça.
>
> **Se você disser sim:** a página mostra o dinheiro de cada projeto dividido desse jeito.
>
> **Dá para voltar?** Sim. Trocar depois só refaz as somas.
>
> **O que disse quem conferiu:** as somas foram refeitas e batem. Não conferido: se os minutos são uma medida justa para
> você.

Ela responde `A`. A página agora mostra:

| Projeto | Tokens (mil) | Minutos | Dinheiro |
|---|---|---|---|
| App do jardim | 250 | 75 | 34,00 |
| Boletim | 60 | 20 | 8,00 |
| Notas da tese | 0 | 15 | 5,00 |
| Total | 310 | 110 | 47,00 |

**O segundo item é um teste:** "Abra a página e diga se serve." As somas estão certas. Quem conferiu aprovou. Mas a Ana
vê o que eles não viram: as notas da tese mostram **0** tokens, e ninguém tinha medido. Ela responde `ainda não. As
notas da tese não têm tokens medidos. Tem de dizer "não medido", e o total tem de avisar que falta uma linha.` O
trabalho volta uma vez, vem certo, e ela aprova.

É o método inteiro num caso pequeno. Duas decisões, uma volta, e a volta veio da única pessoa que sabia o que aquele
zero queria dizer.

**A classe de cada coisa aqui.** Corrigir as somas da página, a IA faz sozinha e conta depois (classe A). Escolher como
dividir o preço e aceitar a página são decisões da Ana (classe B). Se um dia ela puser a página na internet, isso não
volta atrás (classe C), e a IA pergunta de novo, pelo nome da coisa.

## Exemplo 2: as burocracias de uma pessoa

*Também inventado, e um passo além do que a gente sabe: esse uso ainda não foi rodado nem medido.*

O Rui mudou de casa. Ele tem de renovar um documento, trocar o endereço em dois órgãos e pagar uma taxa antes de uma
viagem. Aqui não se escreve código, e o método é o mesmo. O que muda são os papéis e as perguntas.

**Quem faz o quê.** Um *despachante* descobre o que cada órgão pede, monta a lista e rascunha os formulários. Um
*conferente* compara cada item com a página oficial e não prepara nada. O Rui assina.

**O que a IA tem de descobrir no começo.** O que tem de estar na sua mão no fim? Qual prazo não pode ser perdido? Qual
documento é original, e onde ele está? Quem pode assinar?

**As classes, escritas antes de começar.**

| Classe | Aqui | Quem decide |
|---|---|---|
| A | listar o que falta, rascunhar um formulário, montar o calendário dos prazos, resumir uma regra com a fonte | a IA, e conta depois (no começo, ele olha essas também) |
| B | marcar um horário que dá para remarcar, pedir uma segunda via | o Rui |
| C | mandar um documento ou uma mensagem em nome dele, assinar, protocolar, pagar uma taxa, declarar algo em nome dele | sempre o Rui, uma por vez |

**A conferência, escrita antes também.** Para cada documento: existe, está na validade, o nome bate com os outros? Cada
linha termina numa de três respostas: confere, não confere, ou **não deu para conferir**. A terceira nunca conta como
certa. E uma exigência de um órgão só vale com a página oficial ao lado.

**Um item no Gate.**

> **7 · Pagar a taxa da renovação** · decidir: uns 3 min · até sexta
>
> **Em uma linha:** isto não tem volta; só acontece se você disser sim.
>
> **A · Pagar 40 agora (recomendada).** Abre o agendamento de janeiro, a única vaga antes da viagem.
>
> **B · Esperar e conferir o endereço primeiro.** A próxima vaga é em março.
>
> **Dá para voltar?** Não. A taxa não é devolvida.
>
> **O que disse quem conferiu:** o formulário bate com o documento antigo, linha por linha. **Não conferido:** se o
> endereço novo já está no cadastro.

O Rui volta ao chat: "como eu descubro se o endereço novo já está lá?" A IA acha a página onde dá para consultar. Ele
olha, volta e responde `7: A`. Depois paga. A IA prepara tudo até ali, e a mão que paga é a dele.

## Conte o que isso te custa

No fim de uma semana, escreva uma linha:

- quantas vezes a IA te chamou;
- em quantas delas a sua resposta mudou alguma coisa;
- quantos minutos levou, se você mediu. Se não mediu, escreva **"não medido"**. Nunca zero, nunca um chute.

A página ajuda com a primeira: ela mostra quantas vezes a IA te chamou nos últimos sete dias. Se você quiser que cada chamada
pergunte quantos minutos aquilo pediu de você, escreva `measure = yes` no `hatg/local/gate.conf`. Sempre pode deixar em branco.

Se você foi chamado muitas vezes e não mudou nada, algumas dessas B podem ser A. Se aprovou tudo em segundos, escolha
dois itens e confira de novo. O número sozinho não diz qual dos dois casos é o seu.

## O que o portão não faz

O portão guarda o registro. As ferramentas do kit se recusam a escrever que algo foi aprovado quando a resposta registrada é um não, ou
não há resposta. Mas uma ferramenta feita de arquivos não segura a mão de uma IA que roda um comando por fora dela, e não distingue uma resposta sua de uma
que a IA inventou: só a põe onde você pode ver. O que segura um comando de
verdade são as permissões do seu programa de IA. Então deixe ligadas as que perguntam antes, principalmente para a internet, para
apagar e para qualquer coisa fora da pasta do projeto. E não dê a ela senha, cartão nem chave de que ela não precise hoje.

Uma coisa que a sua IA lê também pode tentar dar ordens a ela: uma página da internet, um e-mail, um arquivo de outra pessoa. O kit diz
à IA para não obedecer e te mostrar a frase. Isso diminui o risco e não acaba com ele.
O [SECURITY.md](../SECURITY.md) (em inglês) diz o que o kit protege e o que não protege.

## Quando algo dá errado

| O que você vê | O que fazer |
|---|---|
| Você não entende um item | Não responda. Pergunte no chat e diga qual palavra te travou |
| A IA pede algo que não está na página | Peça para ela pôr na página primeiro. Você não devia aprovar o que não vê |
| Ela diz "pronto" e não mostra conferência | "Pronto" não é prova. Pergunte quem conferiu e o que não foi conferido |
| Um número parece bom demais | Pergunte se foi medido. Uma medida vazia às vezes vira zero |
| Ela chama demais | Peça para juntar as coisas pequenas, e para fazer as A sozinha e contar depois |
| Ela parou por um motivo que não é seu | A mensagem diz quem resolve. Quando estiver resolvido, escreva "continuar" |
| Aparece uma resposta que você não deu | Escreva "Pare. Eu não disse isso", com a hora dela. Nada do que veio dela vale, e pergunte o que já foi feito |

## Para quem instala

- **A língua.** O kit é em inglês e a IA fala a língua da pessoa. As palavras da própria página vêm em inglês e em
  português do Brasil. A instalação ou a IA acerta isso. Para fazer à mão, escreva `lang = pt-BR` no
  `hatg/local/gate.conf`. Outra língua vai no `hatg/local/words.json`, com as mesmas chaves do `hatg/kit/tools/page/words.json`.
- **O que a pessoa muda tem a sua própria pasta,** a `hatg/local/`: frases, cores, letras, regras, papéis e modelos. Uma versão nova do kit toma o lugar da `hatg/kit/`
  e não toca nela. Nenhum arquivo dali afrouxa um portão, e as frases que avisam a pessoa continuam sendo as do kit. O código e a estrutura da página não têm lugar ali.
- **Uma versão nova** entra com `python <o kit novo>/tools/kit.py update --project .`, e o kit sai com `python hatg/kit/tools/kit.py undo --project .`. Os dois mostram antes, e esperam
  um sim. Um projeto que começou com a 0.9.x tem o kit na própria pasta e continua assim.
- **A primeira frase diz `AGENTS.md` de propósito.** Alguns programas leem esse arquivo sozinhos e outros não. Uma
  abertura mais longa, com três linhas fixas que mandam a IA chamar e esperar, está no `templates/SESSION_OPENING.md`
  (em inglês).
- **Se o computador é de outra pessoa,** deixe um atalho do `hatg/gate.html` na área de trabalho dela, explique as três
  palavras lá de cima e fique perto na primeira conversa.
- **Se você deixar uma IA respondendo no seu lugar,** tem de ser outra IA, fora daquela conversa, e pelo menos um portão
  continua seu. Comece com a abertura mais longa, aí de cima, e diga nela quem responde. Aqui o recibo vale o
  trabalho: cada mensagem que você manda, fora da pasta do projeto (`hatg/kit/tools/receipt.py`), e a conferência compara: `python hatg/kit/tools/check.py
  person --receipts "<o caminho do recibo>"`. A gente faz isso porque uma vez um agente respondeu os próprios portões e
  todas as outras conferências passaram. O recibo só prova algo se o agente não consegue escrever nele, nem na cópia do kit que compara.
- **Para testar o próprio kit,** na pasta dele: `python tools/run_tests.py` e `python tools/verify.py`. Saem 0 (passou),
  1 (reprovou) ou 2 (não rodou). O zip que o `tools/package.py` monta vem sem os testes.
- **Se o projeto for para um lugar público,** deixe a conversa de fora: tudo o que está em `hatg/`, menos `kit/` e `local/`. O `events.jsonl` guarda partes do que
  você escreveu no chat, e as notas e o diário também. A menos que você tenha dito sim na instalação, o git já deixa isso de fora.

## O que a gente ainda não sabe

A versão 0.10 é nova, e nenhuma pessoa usou ainda. Ela tem só os testes do próprio kit: levamos três projetos inventados da instalação até o desfazer, no Linux, e ninguém a pôs num projeto de
verdade. Não sabemos quanto tempo a instalação leva para uma pessoa: esse teste não foi feito. Antes dela, uma pessoa instalou a 0.9.1 num projeto que já existia, à mão, em quase 5 horas; quem vai
usar ainda não usou. A 0.9.3 conserta três coisas que essa instalação achou.
A 0.9.2 passou por três corridas simuladas, cada uma com um modelo Claude diferente no trabalho e
outra IA no papel da pessoa: duas entregaram, a do modelo menor não. Um teste de fora achou quatro coisas na 0.9.1 (nele, uma IA fez os
dois papéis): a 0.9.2 conserta três e põe a quarta à vista, uma resposta inventada pela IA. Com a 0.9.1, uma IA no papel da pessoa levou um script pequeno até o fim, e nenhuma pessoa fez isso. A 0.9 passou por duas corridas medidas; as 15 de
antes usaram as versões 0.1 a 0.7, com o autor, com IAs respondendo no lugar dele e com uma IA fazendo o papel de uma pessoa.
[O artigo](article.md#o-que-15-corridas-mostraram) diz como terminaram. Uma pessoa de fora usou a 0.9 e travou na primeira
conversa; a 0.9.1 nasceu disso. Não sabemos quantos minutos de atenção um projeto leva, nem se o mesmo
trabalho sairia melhor sem nada disso. Se você experimentar, o seu relato vale mais do que mais uma corrida nossa. Conte
principalmente onde travou.

---

*Escrito com ajuda de IA. Texto sob CC BY 4.0. As ideias daqui vêm do trabalho de outras pessoas, com crédito no
[artigo](article.md) e no [SOURCES.md](../SOURCES.md), em inglês.*
