# Atlas Recheck — prospective protocol v1

Question: in an executable, authored relational workflow, how much rechecking is needed to preserve exact cached outputs when direct data and construction-guidance metadata change? Test whether following only direct data edges misses stale values; whether complete dependency closure matches fresh recomputation; and whether stopping propagation at unchanged semantic values reduces work without losing answer correctness or the source-version audit trail.

This independently implements the maintenance problem in Section III-A of *Data Agents Need a Map*, arXiv2611.33763v1. The source proposes dependencies beyond direct data inputs but supplies no full maintenance algorithm. Full recomputation is a bounded no-cache baseline; none of these policies is claimed to be the paper's implemented prototype. No DAB data/code is reused, no language model is run, and agent accuracy/token savings are not reproduced. All school names/IDs/values/years are invented. The finite cohort has no sampling uncertainty claim or novelty claim.

## Fixed inputs and sequence

Six families, in order: school counts4,8,16 crossed with plain IDs and odd-row hash-prefixed IDs. School IDs S01…Snn; borough alternates East/West. Two attendance tables A/B have values10+i and20+i for one-based school index i. A's title records2024; B's2025. Types are school; normalizer is identity for plain families and strip_hash for prefixed families. Prefixing applies to odd IDs only initially. An unrelated root contains an arbitrary note. Source root order: attendance_A,attendance_B,schools,title_A,title_B,type_A,type_B,unrelated. Every snapshot records complete root values and content-derived versions.

Twelve cumulative revisions per family, fixed in this order:
1. Append harmless whitespace to title_A.
2. Increase A's first attendance value by7.
3. Correct title_A's year2024to2026.
4. Correct type_A's entity from school to building, making its join unsupported.
5. Change only the unrelated note.
6. Reverse B's row order.
7. Swap the first school's borough.
8. Rewrite every B key to have a leading hash, irrespective of initial formatting.
9. Set type_B normalizer to strip_hash (possibly a semantic no-op in prefixed families).
10. Correct title_B's year2025to2027.
11. Restore type_A's entity to school.
12. Change A's last key to absent S99 and title_A's year2026to2028 together.

No output is examined while generating these inputs. No seed/randomness is used. Six families × twelve revisions give72saved cases. Four policies give288maintenance receipts; three query outputs per receipt give864answer comparisons. Default family1/revision3 is fixed prospectively as the context-year correction example; it is not selected by measured impact. All cases and policies must be retained, including no-ops, failures and agreements.

## Executable workflow and graph

Eight source roots and eleven derived nodes, in this topological order:
- profile_A/profile_B: parse the four-digit year from each title. Semantic output is only the year.
- keys_A/keys_B: produce a sorted distinct raw-ID→normalized-ID mapping from attendance. Direct input is the attendance table; construction guidance is the corresponding type's normalizer. Strip only leading hash characters, no other normalization.
- relationship_A/relationship_B: record entity compatibility (only school is supported), count matched/unmatched normalized IDs against schools, and the normalizer. Direct inputs are keys and schools; construction guidance is the corresponding type. No inferred probability/confidence.
- view_A/view_B: if entity compatibility fails, return an explicit abstention and empty rows. Otherwise perform an inner join of attendance to schools via the key mapping, adding the profile year, and retain sorted missing raw IDs separately. Direct inputs are attendance,schools,keys,relationship; construction guidance is the profile year. Canonical rows are sorted by year,borough,school,value; bag multiplicity is retained.
- answer_A/answer_B/answer_all: aggregate supported view rows by year and borough, returning totals, matched-row count, missing IDs and status complete/partial/abstain. A missing join row makes its answer partial; a rejected branch makes answer_all partial if the other branch remains supported. Never silently call a partial total a complete answer.

Source roots are loaded from each complete snapshot. Semantic fingerprints use canonical compact sorted-key JSON, treating attendance/school root row order as stored (therefore a reorder changes the root); derived keys/views/answers canonically sort their relational output. Output hash excludes evaluation epoch. Root content-version hashes and evaluation/audit records remain separate and are never omitted from exports.

## Policies and endpoints

All policies start with a complete fresh initial cache for each family. Revisions are replayed sequentially; no per-revision reset. At each revision determine changed roots by comparing exact canonical root JSON to the previous snapshot.

1. Full recomputation: evaluate all eleven derived nodes once in topological order.
2. Data-only closure: invalidate descendants using only declared direct-data edges; evaluate that set once in topological order against its own current cache. This is an intentionally incomplete simple lineage control, not a claim about the paper's method.
3. Complete closure: invalidate descendants over direct and guidance edges; evaluate all affected derived nodes once in topological order.
4. Value-sensitive complete graph: process nodes in topological order when any immediate parent has changed semantic output. Changed roots start the process. Re-evaluate against this policy's current cache; continue downstream only when the derived semantic output differs. Root audit versions always advance, even if propagation stops. Every re-evaluated node records all parent semantic fingerprints, output fingerprint and last-evaluated revision. Cached nodes remain justified only if their recorded parent semantic fingerprints match the current parents. The audit trace resolves each logical dependency to the current node receipt; unchanged values do not erase new upstream source evidence.

For each policy/revision save evaluated nodes/order, before/after semantic values/hashes, parent fingerprints, last-evaluated revisions, all source versions, stale derived nodes versus full recomputation, output equality for each of three answers, and provenance fingerprint-consistency checks. Distinguish stale semantic values from unchanged cached values with valid dependencies. A data-only cache may have invalid captured guidance fingerprints even if an answer coincidentally agrees.

Primary correctness endpoint: exact semantic equality of all three answers with fresh full recomputation at every revision. Secondary endpoints: stale derived-node counts, mismatched dependency fingerprints, number of node evaluations, number of view join evaluations, and evaluations whose outputs remain unchanged. These are deterministic work counts, not elapsed time, agent tokens, energy, monetary savings or confidence calibration. No weighted work cost, budget scheduler or post-hoc policy tuning.

## Independent checking and controls

Primary derived views use independently written Python joins/aggregates. An independent checker must rebuild every snapshot's supported views and all three answers with SQLite joins/GROUP BY and compare the complete rows, totals, missing IDs and status; no use of the primary evaluator. Independently reconstruct graph reachability with a Boolean transitive-closure method for both closure policies, and reconstruct value-sensitive trigger decisions/parent fingerprint validity from saved before/after output hashes. Verify all source version hashes and every derived output hash.

Known-answer/negative controls: harmless title whitespace, unrelated-root edit, row reorder, absent join key with explicit partial status, entity incompatibility with explicit abstention, year correction, key normalization repair and multi-root change. Check family counts and the full72/288/864denominators. Permuting input rows before an independent fresh evaluation must preserve canonical relational results. Compare exported provenance root versions to every current snapshot, including revisions where semantic propagation stops.

At least five deliberate corruptions must be rejected: changed answer total, removed guidance edge or omitted required recheck, altered root-version hash, changed view row, and fabricated evaluation count. Retain failures and corrective changes to implementation; sealed inputs/protocol must not be replaced. Run a complete same-environment replay and require byte-identical raw results. Record environment/commands/timings separately from deterministic outputs. Any protocol/cohort amendment must be dated before new scoring and clearly distinguished from exploratory work.

## Application and publication gates

A saved-case app must show the changed roots, labeled direct/guidance edges, policy queue and step replay, actual before/after relations and answer/status differences, aggregate census, methods/source attribution and exact JSON/CSV exports. Clearly label authored data and saved replay. Provide loading, empty, invalid, error/retry and stale-result handling. Check desktop/phone, keyboard/labels/focus, scoped accessibility, failure recovery and actual exported files. Keep manual gaps explicit. Publication requires reviewed allowlisted files, exact-head successful CI, artifact/Git/local/hosted byte equality/custom404, then fresh hosted interaction/export and four phone views. Only afterward count it as published and finalize a private held outreach draft.

No email/form/upstream messages. Required sender harsh.kashyap2001@gmail.com; actual Sent history unknown. Current Professor role and undergraduate-only Faculty Guides pilot do not establish an MS research opening.
