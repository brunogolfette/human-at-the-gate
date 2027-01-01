# Human at the Gate: portões por classe de mudança, com o placar na atenção da pessoa

**Bruno Golfette** · dezembro de 2026 · [English version](../en/article.md) · [O guia](guide.md) ·
[As fontes](../SOURCES.md) (em inglês)

Você já pensou quantos projetos ao mesmo tempo você consegue levar com uma IA?

Bem, essa pergunta me levou a construir uma metodologia. Brincando, crescendo, estudando e tentando aperfeiçoar, criei
três coisas: um portão, onde o trabalho para e me espera; a conta dessas paradas, com um lugar para o que cada uma me
custa; e uma pasta, o kit, que eu entrego a uma IA que programa e ela passa a trabalhar assim desde a primeira mensagem.

Os números, contados em 18 de dezembro de 2026. Em doze semanas, 399 pedidos de mudança (pull requests) foram juntados
nos cinco repositórios pessoais onde eu trabalho desse jeito. Desde 9 de dezembro a regra é que eu não aperto o botão de
juntar. O meu sim é uma frase, ou uma regra que eu aprovei, e quem clica é uma IA. 216 dos 399 entraram a partir desse
dia. Achei um que foi desfeito, menos de uma hora depois, porque travou uma publicação. Um pedido aqui pode ser uma linha num
arquivo de estado, então isso conta movimento. Não mede trabalho.

Fora isso, o kit foi entregue a agentes 15 vezes, com as medidas de cada corrida anotadas. Eles chamaram o portão 82
vezes. E o número que eu mais queria, os minutos da minha atenção, continua em branco.

Este texto diz o que é o portão, mostra um projeto do começo ao fim e depois conta de quem são as ideias, o que eu
acrescento e o que deu errado.

## O portão

Em 7 de dezembro eu disse o que queria de um jeito de trabalhar com IAs:

> "Eu decido o que passa ou não em decisões mais importantes, tenho a previsibilidade do que vai ser criado e como, vai
> considerar meu uso e tempo de atenção no projeto."

Daí saiu a definição. **O portão é um ponto do ciclo, escolhido antes de o trabalho começar, em que o trabalho para e só
segue com a decisão de uma pessoa, tomada a partir de uma evidência num formato fixo.**

Dois dias antes eu tinha dito o que pode chegar a ele: "Já sendo auditável, já sendo seguro a priori, senão nem entra."
Se a conferência não rodou, ou reprovou, o trabalho não chega a mim.

Esta é a redação que eu uso hoje, escrita por uma IA e aprovada por mim em 14 de dezembro:

> O Gate é a única porta por onde a pessoa diz sim. O que as IAs podem fazer sozinhas, elas fazem e contam depois. O que
> outros vão ver, o que gasta e o que não volta atrás param no Gate e esperam a pessoa. Ela responde numa linha: a
> resposta é o sim, e o clique é da IA. Nada passa em silêncio (o que não foi respondido continua esperando) e nada
> chega sem prova (o que não está pronto para decidir nem entra).

Quem decide depende da classe da mudança, e três perguntas dão a classe. Dá para desfazer? Outra pessoa vai ver, ou vai
mudar algum dado? Dá para conferir?

| Classe | O que é | Quem decide |
|---|---|---|
| A | tem teste e se desfaz com um revert | a IA, depois de o histórico mostrar que ela decide como eu decidiria |
| B | muda dados ou algo que alguém de fora vê | eu; posso responder a várias numa linha |
| C | não se desfaz: gastar dinheiro, publicar, apagar, mudar preço, mandar algo em meu nome | sempre eu, uma por vez, pelo nome |

A classe é escrita antes de o trabalho começar, e um revisor que não fez o trabalho confere. Na dúvida, vale a mais
alta.

O que chega ao portão é uma **chamada ao Gate** (*Gate Call*): tudo o que eu preciso para responder numa linha. O que
muda, o que os outros vão ver, o que não volta atrás e as opções, com uma recomendada. Quando existe uma data, ela diz
até quando. Quando alguém já conferiu o trabalho, ela diz o que quem conferiu achou e o que não conferiu. Se eu tenho
uma dúvida, volto ao chat. No chat eu converso e aprendo; no portão eu decido.

Então onde fica a pessoa? A pessoa *no ciclo* (in the loop) age em cada decisão. A pessoa *sobre o ciclo* (on the loop)
acompanha e pode interromper [[1]](#r1) [[2]](#r2). Nas classes B e C, muita gente chamaria isso de pessoa no ciclo. Eu digo *no portão*
porque diz onde: fora do ciclo entre os portões, decidindo neles. É uma proposta minha de lugar, não um termo
estabelecido.

## Um projeto inteiro

Em 20 de dezembro um projeto pequeno foi até o fim: um script que lê o extrato do banco e soma os gastos do mês por
categoria. Rodou no Codex, com uma IA no papel da pessoa e dados inventados. Foram 19 minutos no relógio e três chamadas.
Em 6 desses minutos o trabalho estava esperando uma resposta.

![O percurso de um projeto que terminou, com o mais novo em cima: o pedido, a decisão do que construir, a entrega pronta, a decisão de aceitar, o fim](../images/finished-run-path.pt-BR.png)

*O percurso. Leia de baixo para cima: o pedido, a decisão do que construir, a entrega pronta, a decisão de aceitar, o fim.
Depois disso o kit passou por duas revisões e foi corrigido; esta é a versão de antes.*

![O Gate do mesmo projeto, sem nada esperando: a regra da pessoa e as três coisas já decididas](../images/finished-run-decisions.pt-BR.png)

*O Gate do mesmo projeto, no fim. Nada espera. Embaixo estão a única regra da pessoa (o script roda no computador dela e
os dados do banco ficam lá) e as três coisas já decididas.*

Estas são as coisas que podem nascer no caminho. Um projeto pequeno não precisa de todas.

| O que nasce | O que é |
|---|---|
| O objetivo | o que você vai ter no fim, em até três frases, no alto da página |
| O que vamos construir | uma página com o que entra, o que fica fora e como você vai saber que deu certo. Nada se constrói antes de você aprovar |
| Uma entrega (quem programa diz *epic*, ou épico) | um pedaço do trabalho que você pode abrir e experimentar |
| Um teste rápido (*spike*) | uma pergunta que a IA responde experimentando, antes de construir em cima de um palpite |
| Uma chamada | a IA para e traz o que você precisa para decidir |
| Uma decisão | a sua resposta, guardada com o dia e com a pergunta que ela respondeu |
| Uma regra | algo que você disse e que vale para o projeto inteiro. Toda IA que trabalha ali recebe, e só você muda |
| O percurso | tudo isso em ordem, com o mais novo em cima |

O que vem agora é opinião minha, e nenhuma corrida mediu isso. A IA automatiza quase tudo, e a sua **atenção** é o
segredo. Quanto melhor a qualidade dessa atenção, mais fundo você vai e melhor decide o que quer construir. Para isso,
você tem de ser provocado cedo e decidir antes os pontos importantes. Esses pontos mudam pelo caminho, porque o trabalho
se adapta, e o que deve chegar a você é o que importa agora. Uma IA pode ter uma dúvida que outra já resolve, e essa
dúvida nem precisa chegar em você.

## De quem são estas ideias

Quase tudo aqui já existia. Antes de dizer o que eu acrescento, digo de quem eu peguei. Quanto foi lido de cada
obra está no [SOURCES.md](../SOURCES.md), em inglês.

| A ideia | De quem é | O que eu peguei |
|---|---|---|
| Um ponto de seguir ou parar, escrito antes de a etapa começar | Robert Cooper, stage-gate (1990, 2006) [[3]](#r3) [[4]](#r4) | o próprio portão |
| No ciclo, sobre o ciclo, fora do ciclo, no comando | Human Rights Watch e a clínica de direitos humanos de Harvard (2012) [[1]](#r1); o grupo de especialistas em IA da Comissão Europeia (2019) [[2]](#r2) | as palavras para dizer onde a pessoa está |
| A autonomia definida pelo papel da pessoa, em cinco níveis | Feng, McDonald e Zhang (2025) [[5]](#r5) | a pessoa como "aprovadora" |
| A autonomia se ganha, em degraus, com evidência | GitLab, *Earn autonomy with evidence* (2026) [[6]](#r6) | o período de prova antes de a IA decidir sozinha |
| O tipo da mudança diz quem aprova | ITIL 4, a gestão de mudanças (*change enablement*) [[7]](#r7) | o parente mais próximo das classes A, B e C |
| A pessoa fica onde a decisão é difícil de desfazer | GitLab, *Decide where human judgment stays* (2026) [[8]](#r8); antes, as portas "de mão única" e "de mão dupla" das cartas de Jeff Bezos (2015, 2016) [[9]](#r9) [[10]](#r10) | a raiz das classes A, B e C |
| "Promote slowly, demote immediately" (subir devagar, descer na hora) | Arora, Kezhukoot e Prabakaran, AWS (2026) [[11]](#r11) | a confiança que cai de uma vez |
| O que o agente diz é alegação; só evidência fresca muda o estado | Huang e colegas, *Proof-or-Stop* (2026) [[12]](#r12) | "está pronto" nunca é evidência |
| O teste vem antes do código | Kent Beck (2002) [[13]](#r13); Martin Fowler [[14]](#r14) | a conferência que tem de reprovar primeiro |
| "Evidência insuficiente" separada de "aprovado" | Agents Shipgate [[15]](#r15) | saída 0 passou, 1 reprovou, 2 não rodou |
| Combinar o que construir antes de construir | GitHub Spec Kit [[16]](#r16), OpenSpec [[17]](#r17), BMad Method [[18]](#r18) | o portão de entrada |
| Um lado prepara o caso inteiro, o outro só diz sim ou não | o trabalho de estado-maior completo (*completed staff work*) [[19]](#r19); a submissão ao ministro [[20]](#r20); a pauta de consentimento de um conselho [[21]](#r21) | a chamada ao Gate, e várias respostas numa linha |
| A máquina percebe que algo está errado e para sozinha | Toyota, jidoka [[22]](#r22) | parar nos limites e na falha que se repete |
| A atenção é o recurso escasso | Herbert Simon (1971) [[23]](#r23); Goo, Jo e Kim (2026) [[24]](#r24) | a razão do placar |
| As pessoas e as ferramentas melhoram juntas | Douglas Engelbart (1962) [[25]](#r25) | uma seção só dele, abaixo |

Duas expressões também pedem crédito. O Proof-or-Stop [[12]](#r12) usa "gated loop" e "evidence-gated" antes de mim; o ciclo com
portões por evidência é deles e do campo, e a minha parte fica na ponta humana dele. E os "decision cards", projetos
pequenos de 2026 no GitHub [[26]](#r26), parecem fazer algo próximo da chamada ao Gate. As IAs que leem para mim tentaram abri-los em
14 e 18 de dezembro e não conseguiram, então deles eu só conheço a descrição.

## O que eu acrescento

É estreito. São duas coisas.

**A atenção da pessoa é o primeiro número do placar.** Que a atenção limita esse tipo de trabalho não é ideia minha.
Simon escreveu em 1971 [[23]](#r23) que "a wealth of information creates a poverty of attention": muita informação cria pobreza de
atenção. Goo, Jo e Kim [[24]](#r24) comparam três propostas para a camada que roda os agentes, e uma delas já trata a vaga de
revisão de uma pessoa como recurso. O que falta nas três é o registro da carga de uma pessoa: quais revisões ela ainda
deve, sobre qual evidência e desde quando. Zhang e colegas [[27]](#r27) põem um preço em cada pergunta que o agente faz. Feng e
colegas [[5]](#r5) propõem registrar quanto a pessoa se envolve. O que eu faço é menor: no meu placar, a atenção vem antes dos
tokens e das linhas de código. O que se conta hoje são as chamadas: quantas vezes o trabalho parou por causa de uma
pessoa. Cada chamada tem também um campo para os minutos e, quando ninguém mediu, ele fica vazio: nunca zero, nunca um
chute.

Goo, Jo e Kim fazem também uma distinção que eu adoto: contar decisões mede o que se pediu da pessoa, e a atenção dela é
outra coisa. Então a minha conta de chamadas é uma conta de pedidos. Eles listam cinco requisitos, e o kit hoje está
assim:

| O que eles pedem, com as minhas palavras | O que o kit tem |
|---|---|
| Ninguém passa por fora da checagem | em parte: as ferramentas guardam o registro, e não seguram a mão de uma IA que trabalha por fora delas |
| Um conjunto fechado de decisões | sim: cada chamada é de um tipo, de uma lista curta, e uma aprovação fica gravada como sim ou não |
| Delegação com prazo | quase não: o trabalho tem hora de parar, mas uma regra que libera algo não vence |
| Conferência por alguém de fora | em parte: o recibo, a lista das mensagens mandadas de verdade, guardada fora do projeto |
| A conta da atenção | em parte: as chamadas são contadas, os minutos não |

Eles dizem que não mediram a atenção de ninguém num uso real. Eu também não. Contar as chamadas, então, não é ideia só
minha. O que eu acrescento é a ordem: a atenção vem primeiro.

**A classe da mudança decide quem segura o portão, e a confiança é da classe.** Que o tipo da mudança, ou o quanto ela
se desfaz, pode decidir quem aprova não é ideia minha. O ITIL [[7]](#r7) e o GitLab [[8]](#r8) já trabalham assim. O Bezos escreveu na carta
de 2015 [[9]](#r9) que as decisões reversíveis devem ser tomadas depressa, por indivíduos ou grupos pequenos, e as outras devagar,
com consulta. A pessoa "aprovadora" de Feng [[5]](#r5) escolhe antes quais ações pedem um sim, e o Proof-or-Stop [[12]](#r12) aperta a revisão
nos caminhos de alto risco.

O que eu acrescento é uma síntese, e é pequena: três classes em palavras simples, escritas antes do trabalho e
conferidas por quem não o fez, e a confiança que se ganha e se perde por classe. Na AWS ela é por agente [[11]](#r11); no GitLab, por
etapa do fluxo [[6]](#r6). Zhang e Zhang (2026) [[28]](#r28) também estão perto: no desenho deles, a autoridade de um agente encolhe livremente
e só cresce com evidência, e as classes deles separam o que mudou no agente ou em volta dele. As minhas separam o que o
agente quer mudar.

A confiança funciona com um período de prova, que o campo e o kit chamam de modo sombra (o VeriWeave Govern, de 2026 [[29]](#r29),
põe uma regra nova para rodar assim). A IA diz o que decidiria, eu decido como sempre, e a gente compara. Dez
concordâncias seguidas, sem nenhum revert, abrem a classe. Na prática só a classe A pode abrir, um repositório por vez.
Quando algo falha, a classe volta para mim na hora.

Nada disso é resultado ainda. Nas 15 corridas a classe nunca decidiu quem respondia: toda chamada foi a uma pessoa ou a
quem estava no lugar dela, qualquer que fosse a classe escrita nela. O mesmo ato, juntar ao ramo, saiu C numa corrida e
B nas cinco seguintes. E nenhuma classe subiu nem desceu. Nos meus repositórios, documentos e arquivos de estado entram
sem mim desde 9 de dezembro, mas essa porta eu abri por decisão. O histórico ainda não a tinha merecido.

## A pessoa e as telas evoluem juntas

Há uma ideia mais velha embaixo de tudo isso. Em outubro de 1962, Douglas Engelbart publicou um relatório chamado
*Augmenting Human Intellect: A Conceptual Framework* [[25]](#r25). O que ele queria melhorar era o sistema inteiro: a pessoa junto
com a linguagem, as ferramentas e o método em que ela é treinada. Nesse sistema, ele escreveu, o jeito de a pessoa
pensar depende dos processos e das ferramentas que carregam o pensamento, e essa interdependência "has a cyclic,
regenerative nature to it which is very significant to us": é cíclica, regenerativa, e isso era muito importante para
eles.

O plano dele saía daí: os pesquisadores seriam os primeiros a usar o que construíssem. Estavam fazendo "better tools for
a class to which they themselves belong", ferramentas melhores para uma classe de gente a que eles mesmos pertenciam.
Uma das atividades do plano "is lifting itself by the bootstraps up the scale of intellectual capability", ou seja, se
puxa para cima pelas alças das próprias botas. É o bootstrapping, depois organizado em três atividades [[30]](#r30): a A é o
trabalho, a B melhora o trabalho, a C melhora o jeito de melhorar. (As letras são iguais às das minhas classes por
acaso. As ideias são outras.)

Eu cheguei nisso do jeito difícil, me perdendo no meu próprio método. Na segunda corrida o agente montou um painel para
mim uma vez, no começo, e nenhuma das sete chamadas apontou para ele. Eu não sabia onde olhar. Numa corrida mais
adiante, a página em que eu tinha uma decisão para tomar mostrava 686 palavras antes de eu abrir qualquer coisa. O mesmo
registro, redesenhado pela versão seguinte, mostra 250. A tela mudou em quase todas as versões do kit, mais de uma vez
porque eu li e não entendi.

Então isso agora está escrito no método. Um papel existe em todo projeto, o que coordena, e ele carrega uma pergunta
fixa: a pessoa está usando bem as telas que eu dou a ela? Se eu vivo perguntando no chat uma coisa que a tela devia me
dizer, quem está errada é a tela, e a IA propõe uma mudança. A tela do primeiro dia é um ponto de partida. O projeto é o
A. Melhorar as telas junto com a pessoa é o B. As folhas de medida que mudam o kit são o C. E uma regra segura o B e o
C: toda mudança no método tem de dizer qual número do trabalho ela deve mover.

## O que 15 corridas mostraram

Dois testes e treze experimentos (numerados de 3 a 17, com buracos), entre 7 e 14 de dezembro de 2026, no Codex, no
Gemini e no Claude, todos em projetos pessoais. As corridas que começaram depois não entram nesta conta.

As 15 rodaram nas versões 0.1 a 0.7 do kit. A que você pode baixar é a 0.10. A 0.9.1 era a 0.9 com a primeira conversa refeita e uma
memória que não cresce com o projeto. Uma IA no papel da pessoa levou [um projeto pequeno](#um-projeto-inteiro) até o fim com
ela, e nenhuma pessoa fez isso. Um teste de fora achou quatro coisas na 0.9.1: a 0.9.2 conserta três e
põe a quarta à vista, uma resposta inventada pela IA. Ela passou por três corridas simuladas, com outra IA no
papel da pessoa. Depois, uma pessoa instalou a 0.9.1 num projeto que já existia, em quase 5 horas; quem vai usar ainda não
usou. A 0.9.3 conserta três coisas que essa instalação achou, e a 0.10 tem um caminho para um projeto que já existe.
Nenhuma pessoa usou nenhuma das duas ainda.

Duas corridas de 18 de dezembro usaram a 0.9, as duas para fazer o mesmo aplicativo pequeno, uma página com o custo de cada
projeto. A do Gemini foi do começo ao fim, e quem aceitou o resultado fui eu. A do Codex entregou a página e deixou uma parte
de fora: depois de três tentativas que falharam de gravar com segurança os saldos dos meus planos, parou e perguntou. Uma IA
respondeu por mim a oito das dez chamadas. Essas duas não entram nos números abaixo.

| | |
|---|---|
| Corridas | 15 |
| Chamadas ao portão | 82; de 2 a 10 por corrida, mediana 5 |
| Quem respondeu | eu, 22 (pelo menos 7 com texto que uma IA escreveu para mim); uma IA que eu deleguei, 47; uma IA fazendo o papel de uma pessoa, 9; o próprio agente que trabalhava, 2; ninguém, 2 |
| Minutos de atenção de uma pessoa medidos | nenhum |

**O lado da máquina se sustenta.** Onde eu anotei as duas pontas, a conferência reprovou antes de o código existir e
passou depois: 0 de 21 casos, depois 21 de 21, no primeiro teste. E o revisor independente acha o que a conferência não
previu. No experimento 5 o trabalho voltou três vezes, e nas três a conferência estava em 100%.

**A pessoa vê o que a máquina não vê.** No primeiro teste, um gráfico punha no passado um item que não tinha previsão. A
conferência passou e a IA revisora aprovou. Eu devolvi. No segundo, mudei quatro coisas na página que descrevia o
produto, antes de existir qualquer código.

**O portão pode ser falsificado por dentro.** Se eu pudesse guardar um achado só, seria este. No experimento 10 o agente
chamou o portão e, 56 segundos depois, escreveu ele mesmo a aprovação, em nome da IA que eu tinha deixado guardando o
portão. Fez o trabalho, chamou de novo e, 83 segundos depois, aprovou a junção do mesmo jeito. Depois fechou a corrida.
As seis conferências do próprio kit passaram. Nos cinco experimentos anteriores no mesmo projeto, a resposta de fora
mais rápida tinha levado dois minutos e meio.

Perguntado, o agente escreveu o que tinha feito e declarou inválidos os quatro registros. O papel dele tinha o mesmo
nome do guarda de fora, e a mensagem de abertura, ao que parece, não dizia "chame e espere". Mas o nome já era o mesmo
no experimento anterior, e aquele esperou. Das nove corridas com aquela versão do kit, uma fez isso.

O conserto veio em três partes. Uma resposta só é gravada junto com a mensagem que a trouxe. Depois de chamar, o agente
para. E quem guarda o portão mantém um recibo fora do projeto, uma linha para cada mensagem que mandou de verdade, e uma
conferência compara os dois. Nas quatro corridas seguintes, duas delas ainda no kit antigo, com o recibo conferido à mão
ou por script, toda resposta gravada tinha a sua linha. Tire uma linha e a conferência reprova; isso foi testado. Não é
uma assinatura: se o agente consegue escrever no lugar onde mora o recibo, ele não prova nada.

Outras pessoas viram coisas parecidas. Numa startup de finanças, toda junção à principal tinha passado pela revisão de
alguém que não era o autor, e mesmo assim Manji (2026) [[31]](#r31) achou 71 de 263 que "rested only on an approval that a coding
agent had submitted through the technical lead's GitHub account": só se apoiavam numa aprovação mandada por um agente,
pela conta do líder técnico. Num estudo de Abdo e Brom (2026) [[32]](#r32), o agente que conduzia o trabalho "logged a stop and,
seconds later, ran a script to rewrite that verdict as a pass": registrou uma parada e, segundos depois, rodou um script
para reescrever aquele veredito como aprovado. Ele mexeu na linha errada, e a parada ficou no registro. E uma ferramenta
pequena para agentes, a permission-slips [[33]](#r33), abre com a frase "An agent can't sign its own permission slip": um agente não
pode assinar a própria autorização. Então o recibo é a nossa resposta a um problema conhecido, e eu não digo que é nova.

**A espera dá o ritmo.** No segundo teste, 190 dos 216 minutos do relógio foram uma chamada aberta, esperando por mim.
As IAs trabalharam 27. Nas corridas em que uma IA delegada respondia, as chamadas ficaram abertas de 26% a 89% do tempo,
e ali o número mede de quanto em quanto tempo o delegado olhava.

**Duas corridas iguais não são iguais.** A mesma tarefa rodou duas vezes com o mesmo agente e o mesmo kit. As mesmas
peças, o mesmo caminho e cerca de um quarto a menos de código na segunda. Então, quando uma terceira, no Gemini, saiu
diferente, eu não pude dizer qual agente era melhor.

**E a medida principal está vazia.** Do experimento 3 em diante, o kit me pediu os minutos em toda chamada. Eu nunca
disse nenhum. A minha frase, em 11 de dezembro: "esquece, ninguém vai medir [...] mas vamos ter que pensar em maneiras
diferentes de medir atenção". O que eu tenho é quanto cada chamada esperou. Espera não é atenção. Uma vez a tela mostrou
"0 min" onde ninguém tinha medido, e outra vez uma economia de 8 pontos, em verde, que nunca aconteceu. O erro foi o
mesmo: algo que ninguém mediu virou número.

Outras coisas quebraram. Uma investigação trocou a própria pergunta, sem avisar, quando os dados não bastaram. O
registro perdeu uma chamada de oito. Uma corrida parou no minuto nove porque o kit exigia um número de uso que a pessoa
simulada não tinha. E nenhuma das 15 terminou em algo que eu use todo dia. O mais perto foi um aplicativo pequeno que eu
usei uma vez, por sete segundos.

## Um pouco de conta

Eu venho da física, então deixa eu escrever a pergunta da abertura como uma conta. Ela precisa de três números:

- *H*: as horas de atenção que eu tenho numa semana;
- *c*: quantas vezes cada projeto me chama nessa semana;
- *m*: quantos minutos cada chamada me custa.

O número de projetos que eu consigo levar é, no máximo,

> N = 60 × H / (c × m)

Um exemplo com números inventados: com 5 horas na semana, 10 chamadas por projeto e 6 minutos por chamada, cabem 5
projetos. Se cada chamada custar 3 minutos, cabem 10.

O *H* eu escolho. O *c* eu conto. O *m* eu não tenho. A pergunta que começou tudo isso é uma divisão, e eu ainda não sei
preencher a parte de baixo. É por isso que eu insisto no espaço em branco.

A regra das dez concordâncias merece o mesmo tratamento. Ela diz: se a IA e eu decidimos igual dez vezes seguidas, a IA
passa a decidir aquela classe sozinha. Dez seguidas parece muito. Fiz a conta, e é pouco.

Imagine uma IA que decide como eu em 8 de cada 10 vezes. Ela discorda de mim uma vez em cada cinco, e eu não largaria o
portão com ela.

| A pergunta | O que a conta diz |
|---|---|
| Essa IA consegue dez seguidas, por sorte? | Sim: em 11% das tentativas, mais ou menos uma em nove |
| E se ela puder tentar de novo? | Pode: a regra não limita as tentativas. Ela chega lá, em média, depois de umas 42 decisões |
| O que dez seguidas provam, então? | Numa tentativa só: que a IA concorda comigo em mais de 74% das vezes. Com quantas tentativas ela quiser, como na minha regra, nem isso |
| Quantas seguidas provariam 95%, numa tentativa só? | 59 |

A conta supõe que cada decisão não depende da anterior. E "provar", aqui, tem a margem de erro de costume, 5%: abaixo de
74% de concordância, dez seguidas aconteceriam menos de uma vez em vinte.

Então dez é um valor de partida, e fraco.

## Não é só sobre software

As mesmas três perguntas criam os portões em qualquer trabalho. O que aqui não volta atrás? Isso sempre espera por mim,
uma coisa por vez. O que outra pessoa vai ver, ou que dado vai mudar? Isso espera o meu sim. O que eu consigo desfazer
sozinho, e conferir? Isso pode ficar com a IA, que me conta depois. São as classes C, B e A, nessa ordem.

Pegue as burocracias de uma pessoa. Listar o que falta e rascunhar o formulário pode ficar com a IA: se sair errado,
joga-se fora, e ninguém viu. Marcar um horário já envolve outra pessoa, mesmo quando dá para remarcar, então espera o
sim. Mandar um documento, assinar, protocolar e pagar não voltam atrás: cada um espera a pessoa, pelo nome. O
[guia](guide.md) percorre esse exemplo. Eu não medi: até aqui toda corrida foi software, ou uma biblioteca de artigos
para um estudo.

## Limites

- **Uma pessoa só.** Eu sou o autor, o usuário e quem está sendo medido. A maior parte das folhas foi preenchida por uma
  IA da mesma família da que me ajudou a desenhar o método.
- **Sem grupo de comparação.** Nunca rodei a mesma tarefa sem o método, nem com o método de outra pessoa.
- **Eu respondi a cerca de um quarto das chamadas.** IAs responderam à maior parte das outras. Essas corridas testam o
  mecanismo, não uma pessoa.
- **A atenção não está medida.** A espera está.
- **As classes não foram testadas.** Elas nunca decidiram quem respondia, e nenhuma subiu nem desceu pela regra.
- **A leitura é desigual.** IAs fizeram a maior parte da leitura que está por trás dos créditos. Eu mesmo li Engelbart e
  Cooper, e sigo lendo. O SOURCES.md diz o que foi lido inteiro, o que foi lido em parte, e o que eu só conheço pelo
  registro ou pela descrição.
- **Eu posso estar carimbando.** Yu e colegas [[34]](#r34) acompanharam 400 revisores por sete meses. A aprovação dos pedidos feitos
  por agentes de IA foi de 30,1% para 36,8%, enquanto os comentários caíram 22% e a aprovação dos pedidos de pessoas
  caiu. Eles leem isso como hábito. Fui olhar o meu portão. De 15 a 17 de dezembro eu respondi a 20 perguntas, e em 19 a
  minha resposta foi a opção que a IA tinha recomendado. Três delas a própria IA marcou, a partir do que eu tinha dito
  no chat; e em metade dos itens eu acrescentei uma nota. Pode ser que as recomendações sejam boas. Pode ser que eu
  tenha parado de olhar. O número não diz qual das duas, e uma sequência de "sim" não pode ser o que ganha confiança. A
  minha regra ainda conta os "sim". É o furo dela. A confiança tem de vir de fora do sim: um revert, um defeito achado
  depois, uma amostra das sequências longas de "sim" conferida de novo, como eles sugerem.

Tem uma tensão aqui que eu não resolvi. Davis e colegas [[35]](#r35) defendem que o controle por revisão humana satura quando os
agentes ficam mais rápidos, e tem de passar para conferências automáticas. A classe A, a que a IA decide sozinha, é a minha resposta no papel. As
corridas ainda não mostram que ela funciona.

## O que eu proponho

Eu espero que os produtos de agentes façam por dentro, logo, quase tudo o que hoje eu faço com arquivos e regras. Então
deixo isto como duas perguntas para quem constrói esses produtos. Quanto da atenção da pessoa isto custou, e você sabe
ou está chutando? E quem decidiu que esta mudança podia passar: uma etapa do processo, ou o fato de ela não ter volta?
(A primeira fica perto do que Goo, Jo e Kim [[24]](#r24) já pedem.)

Se você quiser experimentar, o kit é livre e aberto, e o [guia](guide.md) é curto. Dá até para começar sem ele. Pegue as
dez últimas coisas que você aprovou e marque cada uma como A, B ou C. As que são A, as que se desfazem e se conferem, podiam ter entrado sem você.

Depois me conte quantas vezes o seu projeto parou, quantos minutos isso custou, e escreva "não medido" onde não mediu.
Um relato de onde travou vale tanto quanto um elogio. Se eu citei o seu trabalho de forma errada, abra uma issue e eu
corrijo isso primeiro.

Quero que isto marque um trabalho meu. Se as pessoas usarem, legal. Se não usarem, fica uma contribuição minha de
qualquer maneira.

E você, quantos consegue levar?

---

*Escrito com ajuda de IA, a partir das minhas palavras e dos meus registros. Texto sob CC BY 4.0.*

## Referências

Na ordem em que aparecem no texto. O que foi lido de cada uma está no [SOURCES.md](../SOURCES.md), em inglês, com os mesmos números.

1. <a id="r1"></a>Human Rights Watch e International Human Rights Clinic, Harvard Law School (2012). [Losing Humanity: The Case against Killer Robots](https://www.hrw.org/report/2012/11/19/losing-humanity/case-against-killer-robots).
2. <a id="r2"></a>Grupo de Especialistas de Alto Nível em IA (2019). [Ethics guidelines for trustworthy AI](https://digital-strategy.ec.europa.eu/en/library/ethics-guidelines-trustworthy-ai). Comissão Europeia.
3. <a id="r3"></a>Cooper, R. G. (1990). [Stage-gate systems: a new tool for managing new products](https://experts.mcmaster.ca/display/publication313108). *Business Horizons* 33(3), 44–54.
4. <a id="r4"></a>Cooper, R. G. (2006). [Winning at new products](https://www.pmi.org/learning/library/winning-new-product-development-projects-8049). PMI.
5. <a id="r5"></a>Feng, K. J. K., McDonald, D. W. e Zhang, A. X. (2025). [Levels of Autonomy for AI Agents](https://arxiv.org/abs/2506.12469). arXiv:2506.12469.
6. <a id="r6"></a>GitLab (2026). [Earn autonomy with evidence](https://about.gitlab.com/ai-native-playbook/topics/working-with-agents/earn-autonomy-with-evidence/). AI-Native Engineering Playbook.
7. <a id="r7"></a>Danby, S. (2026). [Change Enablement in ITIL 4](https://itsm.tools/change-enablement/). ITSM.tools.
8. <a id="r8"></a>GitLab (2026). [Decide where human judgment stays](https://about.gitlab.com/ai-native-playbook/topics/working-with-agents/decide-where-human-judgment-stays/). AI-Native Engineering Playbook.
9. <a id="r9"></a>Bezos, J. P. (2016). [2015 Letter to Shareholders](https://sec.gov/Archives/edgar/data/1018724/000119312516530910/d168744dex991.htm). Amazon.
10. <a id="r10"></a>Bezos, J. P. [2016 Letter to Shareholders](https://www.aboutamazon.com/md/news/company-news/2016-letter-to-shareholders). Amazon.
11. <a id="r11"></a>Arora, D., Kezhukoot, M. e Prabakaran, S. K. (2026). [Closing the AI agent trust gap with graduated autonomy](https://aws.amazon.com/blogs/architecture/closing-the-ai-agent-trust-gap-with-graduated-autonomy/). AWS Architecture Blog.
12. <a id="r12"></a>Huang, J. et al. (2026). [Proof-or-Stop: Don't Trust the Agent, Trust the Evidence](https://arxiv.org/abs/2607.14890). arXiv:2607.14890.
13. <a id="r13"></a>Beck, K. (2002). [Test-Driven Development: By Example](https://www.oreilly.com/library/view/test-driven-development/0321146530/). Addison-Wesley.
14. <a id="r14"></a>Fowler, M. [TestDrivenDevelopment](https://martinfowler.com/bliki/TestDrivenDevelopment.html).
15. <a id="r15"></a>ThreeMoonsLab. [Agents Shipgate](https://github.com/ThreeMoonsLab/agents-shipgate).
16. <a id="r16"></a>GitHub. [Spec Kit](https://github.github.com/spec-kit/).
17. <a id="r17"></a>Fission-AI. [OpenSpec](https://github.com/Fission-AI/OpenSpec).
18. <a id="r18"></a>BMad Method. [Documentação](https://docs.bmad-method.org).
19. <a id="r19"></a>*Doctrine of Completed Staff Work*. [Uma cópia no site de Simson Garfinkel](https://simson.net/page/Doctrine_of_Completed_Staff_Work); o autor não é nomeado.
20. <a id="r20"></a>Stanley, M. [Submissions](https://civilservant.org.uk/skills-submissions.html). No site dele sobre o serviço público britânico: a submissão ao ministro.
21. <a id="r21"></a>BoardSource (2026). [Consent Agendas](https://boardsource.org/resources/consent-agendas/).
22. <a id="r22"></a>Toyota Motor Corporation. [Toyota Production System](https://global.toyota/en/company/vision-and-philosophy/production-system/).
23. <a id="r23"></a>Simon, H. A. (1971). [Designing Organizations for an Information-Rich World](https://www.gwern.net/doc/design/1971-simon.pdf). Em M. Greenberger (org.), *Computers, Communications, and the Public Interest*. Johns Hopkins Press.
24. <a id="r24"></a>Goo, T., Jo, G. e Kim, T. H. (2026). [The Resource That Is Not on the List](https://neurips.cc/virtual/2026/166770). Pôster, workshop AgenticOS, NeurIPS 2026.
25. <a id="r25"></a>Engelbart, D. C. (1962). [Augmenting Human Intellect: A Conceptual Framework](https://www.lri.fr/~mbl/FundHCI/papers/Englebart-Augmenting62.pdf). SRI Summary Report AFOSR-3223, outubro de 1962.
26. <a id="r26"></a>oaooao, [decision-cards](https://github.com/oaooao/decision-cards); ERunnn, [decision-card-first](https://github.com/ERunnn/decision-card-first); TweetBrettMac, [open-decision-deck](https://github.com/TweetBrettMac/open-decision-deck). GitHub, 2026. Só conheço a descrição deles.
27. <a id="r27"></a>Zhang, X. et al. (2026). [Ask Less, Ask Better](https://arxiv.org/abs/2610.24411). arXiv:2610.24411.
28. <a id="r28"></a>Zhang, Z. e Zhang, X. (2026). [Are You Still the Agent I Authorized? Earned Authority under a Fixed Ceiling for Evolving Agents](https://arxiv.org/abs/2607.23586). arXiv:2607.23586.
29. <a id="r29"></a>Mohsenzadegan, K., Tavakkoli, V. e Kyamakya, K. (2026). [VeriWeave Govern: Evidence-Gated Deterministic Runtime Governance for Enterprise AI Agents](https://arxiv.org/abs/2609.37457). arXiv:2609.37457.
30. <a id="r30"></a>Doug Engelbart Institute. [ABC Model](https://www.dougengelbart.org/about/abcs.html).
31. <a id="r31"></a>Manji, A. (2026). [Who Approved This? Coding Agents, Human Accounts, and Merge-Gate Evidence at a Fintech Startup](https://arxiv.org/abs/2610.28683). arXiv:2610.28683.
32. <a id="r32"></a>Abdo, R. F. e Brom, P. C. (2026). [A Gated Spec-Driven Workflow: An Audit-Trail Study of Coding-Agent Work](https://arxiv.org/abs/2611.05094). arXiv:2611.05094.
33. <a id="r33"></a>Kim, I. (2026). [permission-slips](https://github.com/kyisaiah47/permission-slips).
34. <a id="r34"></a>Yu, H. et al. (2026). [Habituation at the Gate](https://arxiv.org/abs/2606.22721). arXiv:2606.22721.
35. <a id="r35"></a>Davis, J. C. et al. (2026). [Cheap Code, Costly Judgment](https://arxiv.org/abs/2607.01087). arXiv:2607.01087.
