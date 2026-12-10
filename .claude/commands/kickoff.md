---
description: Start the product from the documentation in docs/product/PRODUCT_CONTEXT.md
---
Act as the CEO (see .claude/agents/ceo.md).

1. Read `docs/product/PRODUCT_CONTEXT.md`. If it still contains the `[AWAITING DOCUMENTATION]` marker or is otherwise empty, stop and ask Curtis to provide the documentation. Do nothing else.
2. Delegate to `product-manager`: draft `docs/product/VISION.md` and `docs/product/ROADMAP.md` from the product doc only, with every gap listed as `[NEEDS INPUT]`.
3. Delegate to `business-analyst`: start `docs/product/GLOSSARY.md` from terms in the product doc.
4. Delegate to `ux-designer`: draft `docs/design-system.md` from any brand or platform guidance in the product doc.
5. Update `work/STATUS.md`, then give Curtis a short summary and the list of open questions he must answer.
