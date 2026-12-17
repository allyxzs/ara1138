<p align="center"><img src="assets/demo.gif" alt="ARA 1138 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1138 logo" width="120"></p>

# ARA 1138 — Apoio de Visão

**Suporte prático para enxergar melhor em casa — em texto grande, amarelo sobre preto de alto contraste, só na sua máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1138/actions/workflows/ci.yml/badge.svg)

## O que faz

O ARA 1138 · Apoio de Visão (Vision Support) transforma um perfil curto — suas necessidades (baixa visão, ofuscamento, contraste, leitura, visão noturna, campo visual), as tarefas difíceis (leitura, remédios, cozinhar, escadas, tela, compras, documentos), a iluminação de casa, o tamanho de texto atual e um par de cores texto/fundo — em um **plano prático priorizado**: iluminação, ampliação, contraste, ajustes de tela, ajudas de leitura, segurança em casa e preparo para consulta. Calcula a **razão de contraste WCAG** real (luminância relativa) com veredito AA/AAA, tamanho de letra grande recomendado, percentual de zoom de tela e iluminação alvo em lux.

- Interface acessível por desenho: amarelo sobre preto (19,56:1), texto bem grande com slider de tamanho salvo (100–200%), botões e caixas grandes, foco visível
- Matemática de contraste WCAG 2.x real: preto/branco = 21,00:1, cinza #777 sobre branco = 4,48:1 (reprova no AA para texto normal)
- Plano priorizado com ações concretas (luminária de tarefa, fita de contraste, rótulos táteis de remédios, corrimãos, reabilitação de baixa visão…)
- Interface trilíngue EN (padrão) / PT / ES com preferência salva; a CLI também aceita `--lang en|pt|es`
- CLI + API JSON local, demo offline determinística

## Interface

![ARA 1138](assets/print.png)

## Gráfico gerado pelo próprio código

![chart](assets/grafico.svg)

## Rodar localmente

Sem dependências externas. Só a biblioteca padrão do Python 3.

```bash
./bin/ara1138 demo
./bin/ara1138 demo --lang pt
./bin/ara1138 plan exemplo/perfil.json
./bin/ara1138 grafico assets/grafico.svg
./bin/ara1138 serve   # http://127.0.0.1:11380
make check
```

## Demo determinística

```text
ARA 1138 — Vision Support (demo, 2026-12-17)
Contrast: #777777 on #FFFFFF = 4.48:1 (AA-large-only) · yellow on black = 19.56:1
recommended text: 28 pt (now 12 pt) · screen zoom: 233% · target lighting: 750 lux
Practical plan:
 1. [Contrast] Fix the failing colour pair: darken the text or lighten the background (or use yellow on black) until it passes WCAG AA, ideally AAA.
 2. [Home safety] Relabel medication in large print with tactile marks (raised dots/bands), keep one fixed place per medicine, and never rely on colour alone.
 3. [Magnification] Use large print at or above the recommended size for labels, lists and letters; reprint key documents bigger instead of squinting.
... (16 prioritized actions in total)
```

## Entrada de exemplo

Veja [`exemplo/perfil.json`](exemplo/perfil.json) — dados fictícios e fixos (data de referência 2026-12-17), totalmente offline. Edite necessidades, tarefas, iluminação, `currentFontPt`, `foreground` e `background` e rode `./bin/ara1138 plan exemplo/perfil.json`.

## API local

| Method | Route | Description |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1138","porta":11380}` |
| GET | `/api/demo` | plano da demo determinística |
| POST | `/api/plan` | plano para um perfil JSON (`needs`, `tasks`, `lighting`, `currentFontPt`, `foreground`, `background`, `lang` opcional) |

## Testes

```bash
make test
make check   # tests + chart byte-for-byte diff + demo + example
```

## Privacidade

Roda só em `127.0.0.1:11380`, offline, sem telemetria, sem CDN e sem nuvem. Seu perfil nunca sai da sua máquina; só as preferências de idioma e tamanho de texto ficam salvas em `localStorage`.

## Limites honestos

Isto é **suporte prático apenas** — **não** substitui oftalmologista, optometrista nem profissional de baixa visão, e não diagnostica nada. **Perda súbita de visão, flashes, cortina sobre a visão ou dor nos olhos são urgências: procure atendimento imediato.** As razões de contraste seguem o WCAG 2.x para texto; sugestões de iluminação e tamanho de texto são pontos de partida para ajustar com um profissional.

## Licença

MIT © 2026 allyxzs. See [LICENSE](LICENSE).
