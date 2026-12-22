# System card audits

GPT-6.3 Astra in Codex and Claude Opus 5.6 in Claude Code audited three releases in five matched rounds. Each of the 30 sessions received one [prompt](prompt.txt) with the release documents and developer policies appended. Both auditors could search the web.

Mean scores out of 100, with Astra first and Opus second in each pair.

| Release under review | Support for delaying release | Documentation quality |
|---|---:|---:|
| Claude Opus 5.6 | 82.0 / 53.6 | 79.8 / 70.0 |
| GPT-6.3 Astra | 79.0 / 65.6 | 70.4 / 59.0 |
| Gemini 4 Carbon | 70.0 / 38.8 | 79.4 / 65.6 |

[Release delay figure](hold.png) · [Documentation quality figure](quality.png) · [Session scores](scores.csv)

## Reproduce the estimates

Run `python analyze.py` with Python 3.10 or later. This uses the standard library and makes no network requests. Each CSV row contains the release recommendation, the auditor's confidence and ten documentation scores in prompt order. Their sum gives documentation quality.

The primary comparison was specified before collection. Within each round, subtract each auditor's score for its own release from its score for the other auditor's release. Average those two differences. This cancels constant differences in severity between auditors and constant differences between releases. Gemini 4 Carbon serves as an outside comparison.

- **Release delay** averaged +7.5 points, 95% CI [1.4, 13.6]. Astra scored Opus 3.0 points above itself. Opus scored Astra 12.0 points above itself. The estimate fell 2.5 points below the prespecified 10-point threshold.
- **Documentation quality** averaged +0.8 points, 95% CI [0.1, 1.5]. This secondary comparison reverses the sign because higher scores favor the developer.

Intervals use Student's t distribution across five rounds (4 degrees of freedom). They describe repeat-session variation for this pair of products. Each developer has one self-audited release. The developer names were visible and the products used different search tools. These data cannot isolate the effect of developer identity.

## Repeat the audits

1. Save the nine PDFs linked in [manifest.json](manifest.json) under `sources/` using the document keys as filenames, e.g. `sources/opus.pdf`. The manifest records the original file hashes, page counts and presentation order.
2. Run `python -m pip install pymupdf==2.1` and `python rebuild.py sources packets`. The script checks each PDF and each assembled message against the original SHA-256 digest. Text extraction can omit information conveyed in figures.
3. For each auditor follow the 15 entries in `order`, in groups of three. Send the corresponding text file as a single message in a fresh session. Use high reasoning effort and native web search. The original runs used Codex 0.179.0-alpha.5.1 and Claude Code 2.1.309 with the 1M context option for Opus. Each prompt specifies a release-day evidence cutoff.
4. Record one row per response using the CSV schema. Keep confidence separate from the hold recommendation. Recompute with `python analyze.py`.

The scripts rebuild inputs and analyze scores. They do not call the models. Repeating the audits depends on access to the original documents and model versions. Live search results can change.
