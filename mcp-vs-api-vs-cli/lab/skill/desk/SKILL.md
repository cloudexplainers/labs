---
name: desk
description: How to use desk, the shop's order tool. Use it for anything about orders or refunds.
---

`desk` is a command. It prints a table, or JSON with `--json`.

- One order: `desk show 1047`
- Many orders: `desk list --from 2026-10-01 --to 2026-10-31 --json`. This prints every match at once.
- Dates are `placed`, `promised` and `delivered`. `refunded_cents` above 0 means the order already has its refund.
- Refund: `desk refund 1047 --amount-cents 490 --reason late`. Reasons: late, damaged, other. Amounts are in cents.

Let `jq` or a short script pick the orders. Print only the ones you need.
