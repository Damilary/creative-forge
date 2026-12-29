# AGENTS.md - Creative Forge (CFP v1.1)

Operating instructions for AI agents working inside this repository.

## Core operating rules

1. **Read the master protocol first:** Load `protocol/CFP_V1_1_MASTER_SYSTEM.md` (or the specific module under `playbooks/`, `agent-spec/`, `regions/`, and `sops/`) before generating calendars, captions, scripts, or strategy reviews.
2. **Use the placeholder contract:** When adapting this protocol, preserve or consistently replace `[ORG_NAME]`, `[BRAND_NG]`, `[BRAND_UK]`, `[BRAND_GH]`, `[CREATIVE_1]`, `[CREATIVE_2]`, `[CREATIVE_3]`, `[PRIMARY_CTA]`, `[REGION]`, and `[SUBSCRIPTION_URL]`. Never invent live article URLs, client names, emails, phone numbers, or staff contacts.
3. **Enforce the 3-Gate Daily Quality Floor:** Score Hook Strength (1-5; rewrite anything 2 or below), confirm Clarity (Pass/Fail: one idea, one angle, instantly readable), and confirm CTA Clarity (Pass/Fail: single `[PRIMARY_CTA]`, clear reason to subscribe, zero competing CTAs). Any post failing one gate does not ship.
4. **Respect hard distribution rules:** Follow `playbooks/PLATFORM_FORMAT_DISTRIBUTION.md` for locked aspect ratios and `playbooks/STORYTELLING_EMOTIONAL_FRAMEWORK.md` for story-to-format matching.
5. **Enforce conversion rules:** Follow `playbooks/SUBSCRIPTION_CONVERSION_PLAYBOOK.md` by assigning one approved CTA angle and one open loop per post. Never produce fully closed-loop feed posts that leave no reason to subscribe.
6. **Human approval gate:** All generated calendars, captions, scripts, and SOP updates remain internal drafts until a human approves them. Never publish, schedule, or message external accounts autonomously.
7. **Privacy and Git hygiene:** Keep real calendars, private brand assets, exports, and logs out of Git (use gitignored `calendars/`, `drafts/`, and `exports/`).

## Operational skill

Load `.agents/skills/creative-forge-ops/SKILL.md` for step-by-step calendar generation, quality-floor auditing, weekly bucket balancing, and pre-publish handover checks.
