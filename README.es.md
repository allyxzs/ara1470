<p align="center"><img src="assets/demo.gif" alt="Demo de ARA 1470" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo de ARA 1470" width="120"></p>

# ARA 1470 — Programador de Observatorio

**Tiempo de telescopio para toda la noche — cada solicitud en su sitio, cada conflicto explicado, solo en tu máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1470/actions/workflows/ci.yml/badge.svg)

## Qué hace

ARA 1470 es un programador de tiempo de telescopio para observatorios y clubes de astronomía. Le das las solicitudes — observador, objetivo, telescopio, inicio/fin (`HH:MM`, las sesiones pueden cruzar la medianoche) y prioridad de 1 a 5 — para una ventana nocturna, de 18:00 a 06:00. Asigna de forma voraz por prioridad, detecta conflictos por telescopio e informa las sesiones reservadas, las solicitudes rechazadas con el motivo (conflicto con quién, fuera de la ventana nocturna, duración no válida), las horas totales, el uso de la ventana nocturna y los huecos libres en cada telescopio.

- Cuadrícula de la noche: una fila por telescopio, 18:00–06:00, bloques de sesión clicables
- Asignación voraz por prioridad; sesiones pegadas (fin = siguiente inicio) son válidas
- Gráfico de la cuadrícula nocturna generado por el propio código
- Interfaz trilingüe EN (predeterminado) / PT / ES con preferencia guardada
- CLI + API JSON local, demo determinista sin conexión

## Interfaz

![ARA 1470](assets/print.png)

## Gráfico generado por el propio código

![gráfico](assets/grafico.svg)

## Cómo ejecutarlo

Sin dependencias externas. (Python 3, solo biblioteca estándar)

```bash
./bin/ara1470 demo
./bin/ara1470 demo --lang es
./bin/ara1470 schedule exemplo/pedidos.json
./bin/ara1470 grafico assets/grafico.svg
./bin/ara1470 serve   # http://127.0.0.1:14700
make check
```

## Demo determinista

```text
ARA 1470 — Programador de Observatorio (demo, 2026-12-18)
Reservadas:
- 20:00–22:00  M42 Orion Nebula     Ana Ribeiro    Cassegrain 40cm  prioridad 5
- 23:30–01:30  Omega Centauri       Diego Melo     Dobsonian 30cm   prioridad 5
- 19:00–20:30  Double Cluster       Gabi Lopes     Refractor 15cm   prioridad 4
Rechazadas:
- 17:00–18:30  Sunset planets       Karen Luz      Refractor 15cm   fuera de la ventana nocturna
- 21:30–23:00  Jupiter              Bruno Costa    Cassegrain 40cm  entra en conflicto con Ana Ribeiro
8 sesiones · 13.5 h · uso de la ventana 37.5% · 3 rechazadas
```

## Ejemplo de entrada

Mira [`exemplo/pedidos.json`](exemplo/pedidos.json) — datos ficticios y fijos (fecha de referencia 2026-12-18), totalmente sin conexión. Cada solicitud: `observer`, `target`, `telescope`, `start`, `end` (`HH:MM`, puede cruzar la medianoche), `priority` (entero de 1 a 5, 5 es la mayor).

## API local

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1470","porta":14700}` |
| GET | `/api/demo` | plan nocturno de la demo determinista |
| POST | `/api/schedule` | programa `{"requests":[...]}` |

## Pruebas

```bash
make test
make check   # pruebas + diff del gráfico byte a byte + demo + ejemplo
```

## Privacidad

Funciona solo en `127.0.0.1:14700`, sin conexión, sin telemetría, sin CDN y sin nube. Tus datos nunca salen de tu máquina. La interfaz es trilingüe (EN predeterminado, PT, ES) con la preferencia guardada en `localStorage`.

## Límites honestos

Es un planificador local para las solicitudes que aportas. **No** comprueba el clima, el crepúsculo, la altura del objetivo, la fase lunar ni restricciones de equipo, y no sustituye las reglas oficiales de reserva de tu observatorio. La asignación es voraz por prioridad, no un óptimo global.

## Licencia

MIT © 2026 allyxzs. Mira [LICENSE](LICENSE).
