# Atlas Recheck findings

This is an independently implemented, deterministic maintenance study over invented school-attendance collections. It addresses the maintenance question in Section III-A of *Data Agents Need a Map*, arXiv2611.33763v1. It is not the paper's atlas prototype, a DAB benchmark run, an agent accuracy/token reproduction or a novelty claim.

Six collections, twelve cumulative revisions, four policies and three saved query answers produce 72 revision cases, 288 maintenance receipts and 864 answer comparisons. Inputs and protocol were sealed before workflow evaluation at 2026-12-08T01:19:26.944890+00:00. All cases are retained.

| Policy | Initial evaluations | Revision evaluations | Wrong answers out of 216 | Revision cases with a wrong answer out of 72 | Actual view joins during revisions |
|---|---:|---:|---:|---:|---:|
| Full recomputation | 66 | 792 | 0 | 0 | 102 |
| Data-only dependency closure | 66 | 186 | 96 | 45 | 30 |
| Complete dependency closure | 66 | 315 | 0 | 0 | 57 |
| Value-sensitive complete graph | 66 | 261 | 0 | 0 | 51 |

The simple data-only control follows the attendance tables and other declared direct data inputs, but omits construction-guidance edges. A context-year correction changes the parsed profile; the cached view can keep the old year because its profile-to-view edge is guidance. Type changes and normalizer corrections produce other stale results, which can persist into later revisions. The control is deliberately incomplete; its failure is not attributed to the source paper's implemented system.

The complete graph and value-sensitive policy both match fresh recomputation on every answer and derived node in this bounded cohort. Neither has a mismatched captured dependency fingerprint. Value-sensitive propagation performs 54 fewer revision evaluations than complete closure, 261 versus 315. Including the common initial build, totals are 327 versus 381. It stops propagation when a re-evaluated semantic value is unchanged, such as a title whitespace edit that leaves the parsed year unchanged. Current root content-version hashes and node audit receipts remain in every exported case; unchanged semantic outputs do not erase the changed source evidence.

The default example, fixed before scoring, is family 1/revision 3: four schools, plain IDs, correction of A's year from 2024 to 2026. Fresh A totals are East 31 and West 26 in 2026. A data-only cache retains the earlier year. Missing-key and entity-type cases explicitly return partial answers or abstention rather than presenting incomplete totals as complete.

Work counts are not language-model tokens, elapsed time, energy, money or human effort. The examples contain exact supplied metadata and a complete declared graph; this study does not solve discovering hidden dependencies, confidence calibration, probabilistic semantics, arbitrary cycles, natural-language question interpretation or production concurrency. Zero observed mismatches here do not prove correctness on arbitrary workflows. A topology and mutations motivated by the research question are not a representative sample of real collections.

The independent checker reconstructs relational outputs with SQLite joins, DISTINCT keys and GROUP BY, reconstructs closure with Boolean transitive closure, and independently replays every policy's cache/provenance. It checks 288 receipts, 3,168 cached derived-node values and 864 answers. Eight known-answer controls, 78 joint row-reorder invariances, six planted corruptions and a byte-identical full replay pass.

The first checker run caught a work-counter bug: an abstaining view-function call was counted as a join even though no join took place. The first raw output and failure are retained. The counter was corrected, and the complete cohort rerun. Sealed inputs/protocol and all semantic values were unchanged. The corrected raw result is 3,377,653 bytes, SHA-256 4af1011031921503dc07689993576b10a6b46d4a21aa55284d0e8e380c8aef14. The initial raw hash was ff321ff3491598127469be947d55d87f1c44b1387e28c3ce29f8dac88904fa98; it must never be served as the corrected result.
