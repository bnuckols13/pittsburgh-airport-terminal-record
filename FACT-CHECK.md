# Fact-check engine

Every load-bearing figure in the published story, traced to the document under it. The machine-readable ledgers are in [`02-data/`](02-data/); `03-harness/verify.py` confirms each cited `source_id` resolves to a source archived and hashed in [`01-sources-archive/`](01-sources-archive/), and `build.py` recomputes the headline figures. Run `python 03-harness/check.py` to confirm all of it offline.

## The spine: cost up, demand down

Two curves carry the story. The budget rose 54% while the terminal was built for a level of traffic Pittsburgh has not seen since before the US Airways hub collapsed.

| Figure | Value | Source |
| --- | --- | --- |
| Original budget (Sept 2017) | $1.1B | story-published |
| Final cost (April 2025) | $1.7B | story-published |
| Escalation | **+54% / ~$600M** | recomputed by `build.py` from `cost_revisions.csv` |
| 2024 demand | 9.95M passengers | story-published |
| Designed capacity | 13-15M/yr | story-published |
| Excess capacity above demand | **31-51%** | recomputed from `capacity.csv` |

The escalation is 54.5%; the story reports 54% and this package matches the published figure rather than round up.

## The three vacuums the story names

**1. The financing the authority did not total.** The story reports $129.7M federal (Infrastructure Investment and Jobs Act) and $80M state, with the balance carried by airport revenue bonds whose total and annual debt service the authority did not disclose. Public grants sum to $209.7M; the inferred bond-backed balance is ~$1,490M (`financing.csv`, computed by `build.py` and labeled inferred, since it is a residual, not a disclosed figure).

The archived 2019 Comprehensive Annual Financial Report ([`acaa-cafr-2019`](01-sources-archive/raw/)) establishes the baseline: by 2019 the Authority had defeased roughly $70.9M and carried little long-term airport revenue debt. The terminal's bonds were issued afterward. **Scope caveat, held throughout:** the CAFR reports debt at the Authority level (all airport revenue debt for PIT and AGC), not the terminal project alone, and the current total requires a post-2021 CAFR. The retrieval path is archived ([`acaa-reports-index`](01-sources-archive/raw/)); the exact current figure is tagged `[UNVERIFIED]` until that document is captured, rather than asserted from the residual.

**2. The capacity-demand gap, unexplained.** A terminal designed for 13-15M passengers opened while 2024 demand sat at 9.95M. Airport officials did not explain the gap. The history behind it is in `passengers.csv`: a ~20M hub-era peak in the late 1990s, 15.1M in 2002, the US Airways de-hubbing in December 2004, a 7.8M low in 2013, and 9.95M in 2024.

**3. Permanent jobs, undisclosed.** The Authority claims 14,300 jobs (7,800 direct + 6,500 indirect) and $2.5B in economic impact. How many of the 14,300 construction jobs convert to permanent positions was not disclosed. Every figure in `impact_claims.csv` is labeled `authority_claim` and is not independently verified here; the Center for American Progress write-up ([`cap-pit-terminal`](01-sources-archive/raw/)) is archived as an independent description of the same claims.

## How to check this

```
python 03-harness/check.py
```

Re-hashes every archived source, confirms every cited figure resolves to one of them, and recomputes the cost, capacity, and financing figures. No network, no credentials.

## Open records gaps (documented, not smoothed over)

- **Current total bonds + annual debt service** for the terminal program: not in the archived record. Retrieval path: the latest ACAA Comprehensive Annual Financial Report (via the archived reports index) and MSRB EMMA continuing disclosures under the Authority's CUSIP-6. Until captured, the current figure stays `[UNVERIFIED]`.
- **Terminal-only debt share** vs Authority-wide revenue debt: the CAFR does not break the project out; any terminal-specific debt figure must state that scope limit.
- **Permanent-jobs conversion**: not disclosed by the Authority; a records request or follow-up is the path.
