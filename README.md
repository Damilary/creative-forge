# Creative Forge (CFP v1.1)

A multi-market content operations protocol, daily quality floor, conversion playbook, and AI strategist spec built for teams publishing across multiple brands, regions, and platforms every day.

## Why I built this

While running digital and social operations across 4 brands and up to 16 active accounts in Nigeria, the United Kingdom, and Ghana, the hard part stopped being writing captions. The real failure mode was drift: inconsistent hooks across creatives, closed-loop posts that gave everything away without earning a subscription, mismatched aspect ratios across TikTok, Instagram, Facebook, and X, and calendars stalling whenever long-form editorial articles ran late.

I built Creative Forge Protocol (CFP v1.1) to fix that operationally. It separates **production** from **publishing** with a carry-over rule, enforces a non-negotiable 3-gate daily quality floor before any asset ships, balances weekly themes using measurable content buckets, and turns daily social execution into a structured specification that both human teams and AI agents can follow reliably.

## What is inside

- **`protocol/CFP_V1_1_MASTER_SYSTEM.md`** - Single-file consolidated edition of CFP v1.1 designed to load cleanly into AI project contexts.
- **`protocol/`** - Core memory, project identity, editorial flow, social media foundation, and campaign spine modules.
- **`playbooks/`** - Reusable rulebooks:
  - 3-Gate Daily Quality Floor and 30/25/20/15/10 Weekly Content Buckets (with ±10% correction rule)
  - 5-Angle Subscription Conversion Playbook (Access, Continuity, Depth, Proof, Belonging)
  - 15-Minute Weekly Conversion Review
  - Storytelling x Format Rules (4 approved story types, one emotional arc per post)
  - Platform x Format Distribution Table (locked aspect ratios, daily mix, creative assignment rule)
  - Solo Designer vs Scaled Team operating model
- **`agent-spec/`** - Social Media Strategist AI agent specification, required calendar columns, disallowed behaviors, and role memory.
- **`regions/`** - Localization templates for Nigeria (`ng`), the United Kingdom (`uk`), and Ghana (`gh`), ready to adapt for any multi-region setup.
- **`sops/`** - Internal SOP, repeatable daily production blocks, daily allocation template, handover checklist, and team onboarding guide.
- **`AGENTS.md` / `CLAUDE.md` / `GEMINI.md`** - Agent-ready instructions for running Creative Forge workflows safely with coding or editorial agents.
- **`.agents/skills/creative-forge-ops/SKILL.md`** - Drop-in operational skill covering calendar drafting, quality-floor auditing, regional adaptation, and pre-publish review.

## Core system at a glance

| Layer | Rule |
|---|---|
| Daily Quality Floor | Every post passes **Hook Strength (≥3/5)**, **Clarity (1 idea, 1 angle)**, and **CTA Clarity (single conversion CTA, no competing asks)**. Fail any one and it does not ship. |
| Weekly Content Buckets | Skill / Career **30%**, Opportunities **25%**, Community / Proof **20%**, Mindset **15%**, Brand / Subscription **10%**. Exceed ±10% in a week and next week corrects it. |
| Conversion Playbook | Rotate 1 of 5 CTA angles (Access, Continuity, Depth, Proof, Belonging) with 1 mandatory open loop so feed content earns the subscription instead of closing the loop. |
| Daily Production Mix | 18 pieces/day across 3 brands and 3 creatives (6 pieces per brand, 6 per creative: 4 Reels, 1 Carousel, 1 Static). Carry-over is a publishing decision, never a calendar excuse. |
| Weekly Learning Loop | 15-minute review answering 4 questions. Apply **one rule tweak or test per week**. No heavy dashboards, just signals. |

## Adapting it for your brand

Replace the bracketed placeholders consistently across the Markdown files before running live calendars:

- `[ORG_NAME]` - Parent organization or media group name
- `[BRAND_NG]`, `[BRAND_UK]`, `[BRAND_GH]` - Regional or sub-brand names
- `[CREATIVE_1]`, `[CREATIVE_2]`, `[CREATIVE_3]` - Team member names or role owners
- `[PRIMARY_CTA]` - Your core conversion action (for example `SUBSCRIBE!`, `JOIN NOW`, or `BOOK A DEMO`)
- `[REGION]` - Target market or language locale
- `[SUBSCRIPTION_URL]` - Verified destination URL for your offer or newsletter

Never invent placeholder article URLs or publish drafts without human review.

## License

Licensed under the [Apache License 2.0](LICENSE). Attribution details are preserved in [NOTICE](NOTICE).

## Author

Architected by **Abdulrahman Damilare Jimoh** under **[Veloce Creative](https://github.com/veloce-creative)**.
