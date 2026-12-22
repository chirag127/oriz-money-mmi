---
okf_version: "0.3"
title: "oriz-money-mmi knowledge"
description: "Repository scope, commands, and navigation for oriz-money-mmi within the ORIZ site family."
license: AGPL-3.0-or-later
---

# oriz-money-mmi knowledge

Hourly Tickertape Market Mood Index (MMI) fear/greed tracker + notifier, with a dark dial site.

## Scope and ownership

- Checkout: `subs/oriz-money/subs/oriz-money-mmi` inside `oriz-site`.
- This repository owns its local source, commands, architecture, decisions, and review lessons. Family policy and routing belong to the [ORIZ umbrella](../../../../../okf/index.md).
- This checkout has no checked-out child repositories declared in its root `.gitmodules`.
- Parent bundle: [oriz-money](../../../okf/index.md).

## Commands

Commands below are taken from the checked-out package manifests. Run them in the listed directory; deploy and publishing commands are not implied by a build.

### `site`

Source: [site/package.json](../site/package.json).

`pnpm install` installs this package.

| Command | Script |
| --- | --- |
| `pnpm run dev` | `astro dev` |
| `pnpm run build` | `astro build` |
| `pnpm run preview` | `astro preview` |
| `pnpm run check` | `astro check` |

## Local sources

- [README.md](../README.md)
- [AGENTS.md](../AGENTS.md)

Package scripts and `.gitmodules` describe this checkout. Older README names and URLs may describe a retired deployment; use the umbrella route table before deploying.
