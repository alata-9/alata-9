# Icon sources

All icons are recoloured to the profile palette (sand `#D9C3A0`, or navy `#0E1B2E` on sand badges) and embedded inline in the SVGs.
Each path was matched byte-for-byte against the published npm packages below, so the mapping is verified, not assumed.

| Set | Licence | Package checked |
|---|---|---|
| [Simple Icons](https://simpleicons.org) | CC0-1.0 | `simple-icons` 16.41.0 |
| [Devicon](https://devicon.dev) | MIT | `devicon` 2.18.0 |
| [Lucide](https://lucide.dev) | ISC | `lucide-static` 1.92.0 |

## Stack tiles (stack-v4.svg)

| Tile | Set | File |
|---|---|---|
| JavaScript | Simple Icons | `javascript.svg` |
| TypeScript | Simple Icons | `typescript.svg` |
| Python | Simple Icons | `python.svg` |
| Dart | Simple Icons | `dart.svg` |
| React | Simple Icons | `react.svg` |
| Next.js | Simple Icons | `nextdotjs.svg` |
| Flutter | Simple Icons | `flutter.svg` |
| Node.js | Simple Icons | `nodedotjs.svg` |
| PostgreSQL | Simple Icons | `postgresql.svg` |
| Firebase | Simple Icons | `firebase.svg` |
| Docker | Simple Icons | `docker.svg` |
| Actions | Simple Icons | `githubactions.svg` |
| Vercel | Simple Icons | `vercel.svg` |
| Netlify | Simple Icons | `netlify.svg` |
| Render | Simple Icons | `render.svg` |
| AWS | Devicon | `amazonwebservices/amazonwebservices-plain.svg` |
| Azure | Devicon | `azure/azure-plain.svg` |

Devicon icons use a 128-unit viewBox and are scaled 28/128; Simple Icons use 24 units, scaled 28/24.

## Interface icons (Lucide)

| Used for | Icon |
|---|---|
| About heading | `user` |
| Timeline commits | `rocket`, `globe`, `snowflake` (HVAC app), `briefcase`, `terminal`, `graduation-cap` |
| Stack heading | `layers` |
| Projects heading, GigConnect card | `git-branch`, `handshake` |
| HVAC card | `snowflake` |
| tas-website card | `globe` |
| Header status row | `map-pin`, `briefcase` |
| Footer | `terminal` |
| Activity heading | `activity` |

Brand logos remain trademarks of their owners and appear only to name technologies used.

## Fonts

Only fonts already installed on the viewer's device are used; nothing is loaded from outside the file. Each box has its own family with fallbacks:

| Box | Families (first available wins) |
|---|---|
| Header | Times New Roman (name, subtitle), a monospace stack for the prompt |
| About | Arial / Helvetica (timeline), Georgia (heading) |
| Stack | Courier New (command), Verdana (tile labels), Trebuchet MS (heading) |
| Projects | Georgia (titles), Palatino (descriptions), Courier New (chips), Times New Roman italic (command) |
| Activity | Arial (headline, repositories), Courier New (command), Georgia (counter), Verdana (chart labels) |
| Footer | monospace stack (git push), Times New Roman italic (note), Trebuchet MS (pipeline) |

Typed lines are positioned glyph by glyph using the advance widths of metric-compatible fonts (Times New Roman = Liberation Serif, Arial = Liberation Sans, Courier New = Liberation Mono), so the typing cursor stays aligned. If a viewer lacks the named font the fallback may look slightly different but stays readable.

## Activity snapshot

The heatmap cell levels and the three percentages in `activity-v4.svg` were read from a screenshot of the GitHub profile supplied by the profile owner. Green levels are recoloured to sand tints. It is a snapshot and does not update.
