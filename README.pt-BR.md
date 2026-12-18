<p align="center"><img src="assets/demo.gif" alt="Demo do ARA 1470" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 1470" width="120"></p>

# ARA 1470 — Agendador de Observatório

**Tempo de telescópio para a noite inteira — cada pedido no lugar, cada conflito explicado, só na sua máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1470/actions/workflows/ci.yml/badge.svg)

## O que faz

O ARA 1470 é um agendador de tempo de telescópio para observatórios e clubes de astronomia. Você informa os pedidos — observador, alvo, telescópio, início/fim (`HH:MM`, sessões podem cruzar a meia-noite) e prioridade de 1 a 5 — para uma janela noturna, das 18:00 às 06:00. Ele aloca de forma gulosa por prioridade, detecta conflitos por telescópio e relata as sessões agendadas, os pedidos rejeitados com o motivo (conflito com quem, fora da janela noturna, duração inválida), as horas totais, o uso da janela noturna e as lacunas livres em cada telescópio.

- Grade da noite: uma linha por telescópio, 18:00–06:00, blocos de sessão clicáveis
- Alocação gulosa por prioridade; sessões encostadas (fim = próximo início) são aceitas
- Gráfico da grade noturna gerado pelo próprio código
- Interface trilíngue EN (padrão) / PT / ES com preferência salva
- CLI + API JSON local, demo determinística offline

## Interface

![ARA 1470](assets/print.png)

## Gráfico gerado pelo próprio código

![gráfico](assets/grafico.svg)

## Como rodar

Sem dependências externas. (Python 3, só biblioteca padrão)

```bash
./bin/ara1470 demo
./bin/ara1470 demo --lang pt
./bin/ara1470 schedule exemplo/pedidos.json
./bin/ara1470 grafico assets/grafico.svg
./bin/ara1470 serve   # http://127.0.0.1:14700
make check
```

## Demo determinística

```text
ARA 1470 — Agendador de Observatório (demo, 2026-12-18)
Agendadas:
- 20:00–22:00  M42 Orion Nebula     Ana Ribeiro    Cassegrain 40cm  prioridade 5
- 23:30–01:30  Omega Centauri       Diego Melo     Dobsonian 30cm   prioridade 5
- 19:00–20:30  Double Cluster       Gabi Lopes     Refractor 15cm   prioridade 4
Rejeitados:
- 17:00–18:30  Sunset planets       Karen Luz      Refractor 15cm   fora da janela noturna
- 21:30–23:00  Jupiter              Bruno Costa    Cassegrain 40cm  conflita com Ana Ribeiro
8 sessões · 13.5 h · uso da janela 37.5% · 3 rejeitados
```

## Exemplo de entrada

Veja [`exemplo/pedidos.json`](exemplo/pedidos.json) — dados fictícios e fixos (data de referência 2026-12-18), totalmente offline. Cada pedido: `observer`, `target`, `telescope`, `start`, `end` (`HH:MM`, pode cruzar a meia-noite), `priority` (inteiro de 1 a 5, 5 é a maior).

## API local

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1470","porta":14700}` |
| GET | `/api/demo` | plano da noite da demo determinística |
| POST | `/api/schedule` | agenda `{"requests":[...]}` |

## Testes

```bash
make test
make check   # testes + diff do gráfico byte a byte + demo + exemplo
```

## Privacidade

Roda só em `127.0.0.1:14700`, offline, sem telemetria, sem CDN e sem nuvem. Seus dados nunca saem da sua máquina. A interface é trilíngue (EN padrão, PT, ES) com a preferência salva em `localStorage`.

## Limites honestos

É um planejador local para os pedidos que você fornece. Ele **não** verifica clima, crepúsculo, altura do alvo, fase da Lua nem restrições de equipamento, e não substitui as regras oficiais de reserva do seu observatório. A alocação é gulosa por prioridade, não um ótimo global.

## Licença

MIT © 2026 allyxzs. Veja [LICENSE](LICENSE).
