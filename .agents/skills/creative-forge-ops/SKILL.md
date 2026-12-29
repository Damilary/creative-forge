---
name: creative-forge-ops
description: Multi-market content calendar generation, 3-gate quality floor auditing, weekly bucket balancing, regional localization, and handover checks using Creative Forge Protocol (CFP v1.1).
---

# Creative Forge Operations Skill (CFP v1.1)

Use this skill when running daily or weekly content operations with Creative Forge.

## Step 1: Load the governing modules

Read only the modules needed for the task:
- Master single-file protocol: `protocol/CFP_V1_1_MASTER_SYSTEM.md`
- Quality floor and weekly buckets: `playbooks/DAILY_QUALITY_FLOOR_AND_BUCKETS.md`
- Conversion angles and open loops: `playbooks/SUBSCRIPTION_CONVERSION_PLAYBOOK.md`
- Story types and format matching: `playbooks/STORYTELLING_EMOTIONAL_FRAMEWORK.md`
- Locked aspect ratios and daily mix: `playbooks/PLATFORM_FORMAT_DISTRIBUTION.md`
- Strategist agent rules: `agent-spec/SOCIAL_STRATEGIST_AGENT_SPEC.md`
- Regional voice notes: `regions/ng/region.md`, `regions/uk/region.md`, `regions/gh/region.md`

## Step 2: Check inputs before drafting

Confirm the user supplied:
- Target date range and weekly theme
- Verified live article URLs (if none exist for a slot, replace with a Core post; never invent URLs)
- Past calendars (to prevent repeating articles)
- Active regional/brand placeholders (`[BRAND_NG]`, `[BRAND_UK]`, `[BRAND_GH]`)
- Team owner placeholders (`[CREATIVE_1]`, `[CREATIVE_2]`, `[CREATIVE_3]`)
- Approved `[PRIMARY_CTA]` and `[SUBSCRIPTION_URL]`

## Step 3: Enforce non-negotiable gates on every row

1. **Hook Strength (1-5):** Score each hook. Rewrite anything scored 2 or below.
2. **Clarity (Pass/Fail):** One idea, one angle, readable in seconds.
3. **CTA Clarity (Pass/Fail):** Single `[PRIMARY_CTA]`, clear reason to act, zero competing CTAs.
4. **Open Loop Check:** Pick one (missing step, unshown example, what happened next, unrevealed resource, truncated list).
5. **Story x Format Check:** Match approved story type to platform format using locked aspect ratios.
6. **Bucket Balance Check:** Keep weekly distribution near Skill/Career 30%, Opportunities 25%, Community/Proof 20%, Mindset 15%, Brand/Subscription 10% (correct any bucket exceeding ±10% next week).

## Step 4: Handover & approval

Run every approved asset through `sops/HANDOVER_CHECKLIST.md`. Present calendars and copy strictly as drafts for human review; never publish or schedule autonomously.
