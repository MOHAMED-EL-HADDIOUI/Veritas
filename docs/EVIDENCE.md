# Evidence
Immutable objects with exact quote, location{page,section,paragraph,chunk}, content_hash, retrieved_at, source_url, relevance/entailment/reliability scores. New source version -> new evidence (see packages/evidence, docs/EVIDENCE_MODEL.md). Rules: no evidence object -> no citation; deleted evidence never stays cited (integrity job); citations must resolve (auditor check).
