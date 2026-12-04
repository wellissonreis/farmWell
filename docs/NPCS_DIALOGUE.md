# Mythroot — NPCs and Dialogue Map

Design notes only. Ticket DOC-NPCSTORY. Names are Brazilian; every human is Black (see `art/VISION.md` cast rule). Pacing lives in [EARLY_GAME.md](EARLY_GAME.md). Dialogue lines are pt-BR (final in-game language), notes in English.

Excluded: the two protagonists (player characters, `art/review/68_personagens_novos`, shown also in 77 as portraits 2 and 5) and the straw-hat girl in 25 (superseded, no role).

## NPC table

| NPC | Role | Where / when found | Portrait / sheet |
|---|---|---|---|
| Tia Conceição | Market shopkeeper (seeds, tools, bakery goods) | Village market stall, daily 7-18h; first NPC met (day 1) | 71 (portrait 1), 70 (sheet row 1) |
| Tonhão | Blacksmith (tool upgrades, crowbar, weapons later) | Village smithy 8-17h; rests at tavern at night; met day 2 | 77 (portrait 1 and 6), 56 (interior) |
| Seu Genivaldo | Innkeeper (food buffs, gossip, rumors) | Tavern, all day; open to all from day 1 | 25 (sheet row 2) |
| Seu Zé Raimundo | Old head caretaker of the sanctuary (hidden role) | Appears as a "neighbor" on the farm road at dawn, day 3+; later the barn and valley | 67 (sheet row 1), 77 (portrait 3) |
| Jurema | Stable hand (animal care, feeds, mounts) | Farm road from day 3; later the stable and sanctuary pens | 67 (sheet row 2) |
| Dona Benedita | Scholar of the order (legends, runes, magic teacher) | Village library 9-16h; temple steps at dusk | 67 (sheet row 3), 77 (portrait 4) |
| Mãe Zulmira | Herbalist and healer (potions, remedies, cooking herbs) | Village square herb stall mornings; forest edge afternoons | 70 (sheet row 3), 71 (portrait 3) |
| Lívia | Alchemist (potion crafting, mana recipes) | Village workshop near the fountain; opens after day 8 | 25 (sheet row 4) |
| Seu Osvaldo | Village guard (combat trainer, danger warnings) | Village gate by day, patrols the road at night | 70 (sheet row 4), 71 (portrait 4) |
| Dandara | Young scout (exploration, map pages, forest guide) | Runs between road and Outer Forest; met day 4+ | 70 (sheet row 5), 71 (portrait 5) |
| Caio | Wandering bard (rumors, songs, festival events) | Village square evenings; Mirror Lake pier on festival days | 70 (sheet row 2), 71 (portrait 2) |
| Cléber | Courier and trail guide (letters, fast-travel waystones) | Rural road with his mule; delivers the first letter on day 5 | 70 (sheet row 6), 71 (portrait 6) |
| Seu Otávio | Suspicious outsider merchant (rare goods, wants creatures) | Roadside cart, first visit day 7, then returns irregularly | 25 (sheet row 6), 67 (sheet row 4) |
| Vô Anacleto | Old fisherman (fishing, pond and lake lore) | Farm stream and village pond mornings; Mirror Lake pier later | 25 (sheet row 3) |
| Pipoca | Village kid (tips, side errands, friend of animals) | Village square, roams everywhere | 25 (sheet row 5) |

## Who to talk to (discovery graph)

Arrow = "unlocks". Early-game tiers T0-T4 match [EARLY_GAME.md](EARLY_GAME.md).

```
T0 (day 1-3, farming only)
  Tia Conceição --> seeds (all season basics), shipping tips, sells watering can upgrade ticket
  Tonhão --------> tool upgrades (hoe/can/axe L2), later: crowbar order
  Seu Genivaldo -> food buffs, rumors ("the old farm had a barn nobody opened")
  Vô Anacleto ---> fishing rod, pond fishing (extra gold)
  Pipoca --------> hints, small errands, tips about every other NPC

T1 (day 3-5, quiet signs)
  Seu Zé Raimundo -> "your relative's habits", sanctuary hints (dismissible)
  Jurema ----------> animal care, buy coop/pen (classic animals only)
  Cléber ----------> LETTER (day 5+) --> points to the sealed barn cellar

T2 (barn gate: day 5+ AND crowbar bought)
  Tonhão (crowbar, 800g) --> opens barn cellar --> EGG
  Dona Benedita ----------> "first creature legend" (first dragon in old tales)
  Seu Otávio -------------> offers to buy the egg (refuse = story path, accept = bad ending branch, optional)

T3 (first creature hatched, bond heart 1)
  Jurema ----------> creature feeding and care, sanctuary pens
  Dona Benedita ---> first spell (vine whip, Q), runes, grimoire
  Mãe Zulmira -----> healing potions, herb recipes
  Lívia -----------> mana potions, alchemy (after day 8)

T4 (first spell learned)
  Seu Osvaldo ---> combat training, first enemy warning
  Dandara -------> Outer Forest route, first fog-of-war map page
  Cléber --------> waystone fast travel
  Caio ----------> festival, Mirror Lake rumor (later arcs)
```

Rules: no NPC blocks farming or shop access. Farmer mode (see `docs/FARM_SYSTEMS.md`) mutes T1+ story prompts but keeps every shop line (seeds, tools, animals, upgrades).

## Sample dialogue (pt-BR)

### Tia Conceição
- "Bom dia, meu bem! Chegou agora? Essa fazenda tá abandonada faz anos, mas a terra é boa."
- "Semente de milho a vinte moedas. Planta hoje, colhe em quatro dias, e eu compro de volta mais caro."
- "Leva um pãozinho pra viagem. Vai que o dia rende, né?"
- "Guarda as moedas, filho. Quem junta no começo não passa aperto no inverno."

### Tonhão
- "Essa enxada tá mais velha que meu avô. Traz ferro e umas moedas que eu deixo ela nova."
- "Pé de cabra? Hmm... pra abrir porta emperrada de celeiro, é? Oitocentas moedas, e eu não faço pergunta."
- "Ferro bom não tem pressa. Volta depois de amanhã."
- "Se algum dia precisar de espada, eu faço. Mas torço pra você só precisar de enxada."

### Seu Genivaldo
- "Senta aí, a casa é sua! Hoje tem feijão tropeiro e cerveja de gengibre."
- "Dizem que o pessoal da fazenda velha sumia pro fundo do celeiro de madrugada... conversa de bêbado, claro."
- "Quem come aqui trabalha melhor. Cada prato dá mais energia pro dia."
- "Fofoca é de graça, o prato é que custa."

### Seu Zé Raimundo
- "Cuido daqui há mais tempo do que sua família pisa nessa terra. Pode me chamar de vizinho."
- "Sua parente deixava a porta do celeiro fechada. Tinha motivo. Ainda tem."
- "A terra lembra de quem cuida dela. Escuta com calma."
- "Quando estiver pronto, eu te mostro o que tem atrás do celeiro. Não antes."
- "Esses bichos não são lenda, filha. Só ficaram esperando."

### Jurema
- "Opa, cheguei de mansinho! Sou a Jurema, cuido de bicho desde que aprendi a andar."
- "Galinha feliz bota mais ovo. Fala com elas, é sério."
- "Esse filhote tá com fome e com medo. Fica quieto, deixa ele vir."
- "Já viu escama de perto? Eu já. Nunca contei pra ninguém... até agora."

### Dona Benedita
- "Ah, uma leitora nova! Poucos sobem aqui. Os livros sentem falta de gente."
- "Contam que no Vale Esquecido o primeiro dragão nasceu de um ovo coberto de musgo."
- "Magia não é truque, é conversa. Primeiro você aprende a ouvir."
- "Esse símbolo na sua porta... é da antiga ordem. Onde você achou?"
- "Tome este grimório rachado. Ele escolheu você, eu só entrego."

### Mãe Zulmira
- "Chega mais, menino. Erva de cura quer mão calma."
- "Camomila pra nervo, arruda pra mau-olhado, e hortelã pra tudo mais."
- "Esse cheiro de pomada é a minha receita. Cada ferida fecha no tempo dela."
- "Se se machucar na mata, volta aqui. Eu não cobro de quem planta."

### Lívia
- "Cuidado com o frasco azul! O vermelho é só xarope, o azul eu ainda tô testando."
- "Poção de mana: erva-lua, água de nascente e um pingo de paciência."
- "Se trouxer escama de dragão, eu faço qualquer coisa. Qualquer coisa mesmo."
- "Meus óculos de proteção salvaram meu cabelo duas vezes. Nunca saio sem eles."

### Seu Osvaldo
- "Alto lá! Ah, é você. Pode passar, a estrada tá mais perigosa que de costume."
- "Não é questão de força, é de postura. Pés firmes, joelho dobrado."
- "Vi pegada estranha perto do bosque. Se vir algo, não corra. Recue devagar."
- "Combinação é isso: acerta uma, acerta outra, e a terceira derruba. Tenta de novo."

### Dandara
- "Psiu! Conheço cada atalho da mata, por uma moedinha eu levo você."
- "Aquela pedra com marca? Já vi três iguais. Tem coisa debaixo da terra."
- "A névoa só fecha pra quem não conhece o caminho. Eu conheço."
- "Anota o mapa, eu desenho a trilha enquanto a gente anda."

### Caio
- "Uma moeda e uma história! Ou uma história só, se a moeda não aparecer."
- "Canto a canção do lago que brilha de noite. Já viu? Não? Ainda vai."
- "Todo mundo tem uma música. A sua tá meio desafinada, mas é bonita."
- "Dia de festa na praça, não perde! Eu levo o violão, você leva o apetite."

### Cléber
- "Correio! Tenho carta com seu nome, e olha que o remetente já não tá mais por aqui."
- "Minha mula Esperança conhece a estrada melhor que eu. Eu só dou palpite."
- "Marco de viagem rápida? Acha ele na estrada, eu só mostro onde."
- "Carta sem resposta é coisa triste. Responde logo, tá?"

### Seu Otávio
- "Boa tarde, boa tarde. Otávio, comerciante de raridades. Tudo legal, tudo documentado."
- "Ouvi dizer que tem coisa especial nessa fazenda. Eu pago bem por curiosidades."
- "Preço não é problema. O problema é quem mais está procurando."
- "Pense com carinho, meu caro. Eu volto na semana que vem."

### Vô Anacleto
- "Peixe é igual gente: bom de prosa quando tá com fome."
- "Essa vara era do pai do seu parente. Fica com ela, não vale nada pra mim."
- "Tem uma sombra funda no lago. Nunca peguei. Nunca perguntei o nome."
- "Silêncio. Se você falar, ele escuta."

### Pipoca
- "Moço! Moça! Sabia que o ferreiro tem medo de abelha? Segredo!"
- "Se achar uma pedra brilhante, me mostra! Eu guardo uma coleção."
- "Posso ajudar a regar? Por uma balinha de rapadura eu rego tudo."
- "Vi uma luz verde no celeiro ontem. Juro por tudo!"
