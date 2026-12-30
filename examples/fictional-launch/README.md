# Fictional multi-market skills workshop launch

This launch pack is invented. It contains no real accounts, contacts, campaign
metrics, or official holiday dates. The optional `CA` market demonstrates a
custom preset alongside `NG`, `UK`, and `GH`.

## Inputs and expected results

| Input | Contract | Expected result |
| --- | --- | --- |
| [buckets.json](buckets.json) | [Bucket schema](../../schemas/buckets.schema.json) | 100 items, exact targets, all buckets pass |
| [quality.json](quality.json) | [Quality schema](../../schemas/quality.schema.json) | Three items pass; the UK hook meets the 3/5 minimum |
| [review.json](review.json) | [Review schema](../../schemas/review.schema.json) | 1,200 impressions, 50 clicks, 13 subscriptions; 4.1667% clicks per impression and 26% subscriptions per click |
| [cadence.json](cadence.json) | [Cadence schema](../../schemas/cadence.schema.json) | Four slots each for CA, GH, NG, and UK; the GH pause is respected and the NG workshop is reserved |

Run the [CLI workflow](../../README.md#cli-workflow) from the checkout root.

## Decision rules

- **Buckets:** Count each item once. The target shares for skill/career,
  opportunities, community/proof, mindset, and brand/subscription are
  30%, 25%, 20%, 15%, and 10%. The relative drift calculation is
  `(actual_share - target_share) / target_share`. A 30% target therefore accepts
  27% through 33% inclusive. Exact count arithmetic determines pass/fail;
  printed percentages are rounded. Adjustments assume a fixed total and are
  diagnostics, not an automatically rebalanced plan. Small totals may be infeasible.
- **Quality:** The reviewer records the hook score (1–5), whether there is one
  understandable idea and angle, whether the subscription reason is clear, and
  whether there are competing CTAs. Include `SUBSCRIBE!` or the configured
  `primary_cta` in `cta.text` as a standalone literal phrase, ignoring case. One
  failed gate fails the item. A pass is not publishing approval.
- **Review:** Use a Monday start date and nonnegative integer counts. Rank by the
  sum of saves, clicks, DMs, and comments; break ties by subscriptions and then
  ascending post ID. Omit posts with no ranking signals from the top three.
  Rate denominators of zero yield JSON `null` and Markdown `N/A`. Rates report
  the supplied attribution data; they do not imply unique users or causality.
  Supply one `next_test` or fill the review prompt during the meeting.

## Cadence rules

- `NG` defaults to `Africa/Lagos`, `UK` to `Europe/London`, and `GH` to
  `Africa/Accra`; other market codes require `time_zone`. Each cap applies only
  to the market, using local days and local Monday–Sunday ISO weeks. Only slots
  within the requested range count; use full weeks or account for prior posts
  yourself when planning a partial week. Caps are maxima, not guaranteed targets.
- The date range is inclusive and limited to 31 days. Each window is local and
  half-open: start included, end excluded, with a default 60-minute interval.
  Split overnight windows across days. Overlapping windows deduplicate within a
  market. Regular times that disappear or repeat during DST are skipped and
  reported. An invalid or ambiguous reserved time is an input error.
- A `block` event prevents all slots on its date. A `reserve` event adds an
  explicit time that can be outside regular windows and takes priority over
  regular slots; overlapping normal candidates become one reserved slot.
  Conflicting blocks/reservations or reservations exceeding caps are input
  errors. The remaining capacity is filled chronologically, not evenly spread.
- Check official holidays, time-zone policy, channel mix, and editorial readiness
  separately. The planner drafts proposed slots; it never schedules or publishes.
