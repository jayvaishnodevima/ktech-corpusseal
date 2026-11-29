# CorpusSeal

**Catch repeated text across train and test before trusting an NLP score.**

CorpusSeal scans two JSONL files for normalized exact matches and character-shingle near duplicates. The report contains row IDs, similarity, and label conflicts, but no raw text. It runs locally with Python 3.10+ and no runtime dependencies.

```sh
python -m pip install git+https://github.com/jayvaishnodevima/ktech-corpusseal.git
corpusseal --train train.jsonl --test test.jsonl --threshold 0.75 --report leakage.json
```

Each JSONL row needs string `id`, `text`, and `label`. See `examples/`. Exit code `0` means no pairs met the threshold, `1` means findings, and `2` means invalid input. For a local demonstration, run `python -m corpusseal.cli --train examples/train.jsonl --test examples/test.jsonl` from the repository root; it deliberately exits `1` because the sample has a repeated sentence.

This is a lightweight preflight for cross-split text contamination. Cleanlab's broader data quality tooling can inspect near duplicates with embeddings; this tool focuses on a simple two-file gate and a report that omits source text. It does not detect semantic paraphrases with no shared character shingles. Normalization removes punctuation and case; 5-character shingle Jaccard is a lexical similarity measure, not a learned semantic model. Near-match thresholds depend on your corpus. Manually review flagged IDs before changing any test set.

Reports omit text but row IDs and labels may still be sensitive. Keep reports private when those fields are sensitive. This tool does not upload data. MIT licensed.
