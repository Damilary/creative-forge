# Daily Workflow (3 Creatives, 18 Pieces/Day)

## Daily Output Target (Mon-Fri)
- **Total produced:** 18 unique source assets/day (20 platform placements)
- **Split:** 9 Article-led + 9 Core-led
- **Per creative:** 6 unique source assets/day (`[CREATIVE_1]`, `[CREATIVE_2]`, `[CREATIVE_3]`)

Daily source set: 18 unique assets (10 Reels, 5 Carousels, 3 Statics) expands to 20 placements (10 Reels, 6 Carousels, 4 Statics): Instagram 6, Facebook 6, TikTok 5, X 3. C01 is reused as an X carousel thread, and S01 is adapted as an X 9:16 static. No other source asset is reused.

Use the exact source asset IDs and platform reuse map in
`playbooks/PLATFORM_FORMAT_DISTRIBUTION.md`. Rotate the format assignment
weekly: one creative receives 4 Reels / 1 Carousel / 1 Static; the other two
receive 3 Reels / 2 Carousels / 1 Static each.

## Article-Led Production Rule (9/day)
Each creative produces **3 article posts/day**:
- `[BRAND_NG]` (1) + `[BRAND_UK]` (1) + `[BRAND_GH]` (1, if live link exists)
- If a brand has **no usable live article link**, that slot converts to **Core** (never use placeholders)

## Format Priority Order
1. **Reel 9:16** (primary)
2. **Static 1:1** (safe fallback where allowed)
3. **4:5** (keep key text/subject inside a 3:4 safe zone for profile grids)
4. **Carousel** (when step-by-step clarity helps)
5. **Short clip reel** (cutdowns)

Verify exact per-platform allowances in `playbooks/PLATFORM_FORMAT_DISTRIBUTION.md`.

## Repeatable Daily Timeline
- **Day -1 (6:00 PM):** Strategist finalizes calendar rows and shares live links.
- **Day 0 (9:00 AM):** Creatives pull assignments from `sops/DAILY_ALLOCATION_TEMPLATE.md`.
- **Block A (9:00 AM - 12:30 PM) - Article-led (9 pieces):** 3 per creative; confirm live article URL + `[PRIMARY_CTA]`.
- **Block B (1:30 PM - 4:30 PM) - Core-led (9 pieces):** 3 per creative (publication, subscription, workshop, testimonial, partner, AI UGC, community prompts); test hook and format variations.
- **Block C (4:30 PM - 5:30 PM) - Internal QA & Approvals:** Upload assets to shared drive, run `sops/HANDOVER_CHECKLIST.md`, approve only passing assets for scheduling.

## Default Posting Cadence
- **10:00 AM:** Article post (per brand)
- **3:00 PM:** Core post (per brand)
- Approved extra tests can roll to Stories, Threads, X, or subsequent carry-over days.
