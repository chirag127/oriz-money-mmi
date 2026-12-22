# oriz-mmi - agent guide

## Commands

Run in `site`; commands come from `site/package.json`.

- Install: `pnpm install`.
- dev: `pnpm run dev`.
- build: `pnpm run build`.
- check: `pnpm run check`.
- preview: `pnpm run preview`.

## Ownership

- This scope is `subs/oriz-money/subs/oriz-money-mmi` inside the ORIZ family.
- Repository knowledge: [okf/index.md](./okf/index.md).
- Family instructions: [oriz-site AGENTS.md](../../../../AGENTS.md).
- Workspace standards: [C:/ws/AGENTS.md](../../../../../../../../AGENTS.md).
- Parent instructions: [AGENTS.md](../../AGENTS.md).
- Parent bundle: [okf/index.md](../../okf/index.md).
- Parent instructions: [AGENTS.md](../../AGENTS.md).
- Put implementation details and review lessons in the owning repository bundle. Work in the child first, then update parent Git pointers bottom-up.

## Rules

- Inspect source HTML before changing scraper selectors or URLs. Keep missing and stale values explicit.
- Commit scraper state and notification deduplication data together. Queue scheduled jobs rather than canceling active runs.
- Secrets stay outside tracked files. Parser tests use fixtures and mocked network responses.
- Keep credentials out of tracked files. Preserve existing child work. Do not create CLAUDE.md or log.md.
