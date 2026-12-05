# Terra Globo

Um único HTML com a Terra girando em tela cheia: dia, noite, luzes das cidades, nuvens, aurora e atmosfera. Agora com **eventos** a cada ~7 s (avião, explosão, tubarão saltando, baleia, meteoro, foguete, tempestade com raios, vulcão, fogos, OVNI, satélite, navio, cometa, golfinhos, chuva de meteoros) e **som sintetizado** (sem arquivos de áudio).

## Como usar
Baixe `terra-globo.html` (ou `index.html`, é o mesmo arquivo) e abra no navegador. Funciona offline: three.js e as texturas estão dentro do arquivo.

- Duplo clique ou tecla **F**: tela cheia
- `?vel=70`: segundos por volta (padrão 70; menor = mais rápido)
- `?zoom=1.06`: tamanho do globo (padrão 1.06)

Exemplo: `terra-globo.html?vel=40&zoom=1.2`

## Texturas usadas (2576×1288)
Dia, noite e nuvens, as mesmas do projeto Earth Infinity (pasta `texturas/` do repositório `earth-infinity`).
Relevo opcional, carregado se houver internet:
https://cdn.jsdelivr.net/npm/three-globe@2.31.0/example/img/earth-topology.png

## Eventos e som
- O som liga no primeiro toque/tecla (regra dos navegadores). **M** silencia.
- `?ev=baleia` repete só um evento (aviao, explosao, tubarao, baleia, meteoro, foguete, tempestade, vulcao, fogos, ovni, satelite, navio, cometa, golfinhos, chuva de meteoros)
- `?pausa=5` segundos médios entre eventos (padrão 6.5)
- `?tempo=1.6` duração de cada evento (padrão 1.6; 1 = como antes, 2.5 = bem mais longo e lento)
- `?som=0` sem som

## Imagens (pasta `imagens/`)
- `cenas/`: 12 cenas de aproximação 16:9 (uma por evento) geradas para o vídeo
- `apoio/`: 13 imagens de abertura, transição e fechamento
- `recortes/`: os 8 PNGs transparentes usados no globo (golfinho, navio, foguete, tubarão, baleia, avião, OVNI, satélite)
- `recortes-originais/`: golfinho, navio e foguete como chegaram (com xadrez desenhado dentro do JPG)
- `fundo-verde/`: tubarão, baleia, avião, OVNI e satélite em fundo verde (a fonte dos recortes transparentes)

## Desempenho e nuvens
- As nuvens só aparecem onde um evento precisa delas (tempestade). Sem evento, o globo fica limpo.
- Resolução adaptativa: se o aparelho engasgar, o globo reduz a resolução sozinho. `?pr=1` força resolução 1x.
- Animais e navio só nascem em oceano aberto, longe da costa e de lagos; foguete, vulcão, explosão e fogos só em terra firme.

## Música
`audio/espacial.mp3` (3:22, 76 BPM, Ré menor): trilha espacial original gerada por código (`musica/gerar_espacial.py`), toca em laço sem emenda depois do primeiro toque na tela. O HTML precisa estar publicado junto da pasta `audio/` (Netlify/GitHub Pages). Aberto direto do disco (file://), o navegador bloqueia o arquivo e fica só o som sintetizado.
- `?musica=0` desliga a trilha, `?mvol=0.4` muda o volume (padrão 0.6). Tecla M silencia tudo.

## Câmera de cinema e novos eventos
- Abertura de ~10 s com a logo Vecorion e a Lua (a câmera se aproxima da Terra); fecho com a logo a cada ciclo (`?ciclo=202` s, igual à música). `?intro=0` desliga abertura/ciclo.
- A câmera dá zoom no evento em andamento; a cada ~15 s há um corte de cena em tela cheia com as imagens de `imagens/cenas/` (publique a pasta `imagens/` junto do HTML; `?cortes=0` desliga).
- Eventos novos: tornado, onda gigante, cardume, balões, tempestade de areia, aurora, chuva na floresta. Meteoros em chuva agora é `chuvameteoros`.
- Relâmpagos iluminam as nuvens por dentro.
