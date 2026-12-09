<div align="center">
  <img src="../assets/brand/sign2text-observation-language.webp" alt="An editorial illustration of a signing hand, motion paths, and language fragments." width="49%" />
  <img src="../assets/brand/text2sign-motion-language.webp" alt="An editorial illustration of embodied motion and expressive digital language." width="49%" />
</div>

# Research

Signify is an active machine-learning research and product effort. This page indexes the research
that has been cleared for public reading. The canonical, always-current portal is
[signify-ai.org/research](https://www.signify-ai.org/research).

## Published findings

| Date | Program | Publication | Type | Status |
| --- | --- | --- | --- | --- |
| 2026-08-13 | Sign2Text | [What we learned before scaling Sign2Text](https://www.signify-ai.org/research/sign2text/what-we-learned-before-scaling) | Research note | Current |
| 2026-08-12 | Text2Sign | [A working motion pipeline is not yet learned signing](https://www.signify-ai.org/research/text2sign/native-v4-output-quality) | Research note | Current |
| 2026-07-20 | Text2Sign | [A valid render is not a valid sign](https://www.signify-ai.org/research/text2sign/smplx-reconstruction#negative-results) | Research note | Rejected baseline |
| 2026-07-18 | Text2Sign | [Video-native SMPL-X reconstruction for Ghanaian Sign Language](https://www.signify-ai.org/research/text2sign/smplx-reconstruction) | Technical report | Current |

Machine-readable metadata: [`publications.json`](./publications.json).

## Evidence boundary

> Product plumbing, renderability, proxy metrics, and demonstrations are not evidence of
> unrestricted Ghanaian Sign Language accuracy. Strong language-quality claims require native or
> fluent signer review under the published evaluation contract.

### What we do not claim

- That the current system performs reliable open-ended Ghanaian Sign Language translation.
- That a valid SMPL-X render proves correct signing, handshape, meaning, or comprehension.
- That automatic lexical, semantic, similarity, or confidence metrics are absolute translation
  accuracy or evidence of human comprehension.
- That the reconstructed corpus is 3D ground truth rather than model-derived supervision.
- That proxy medical metrics establish clinical accuracy or safety.
- That the sealed evaluation test has been consumed or should now be opened.
- That more training on the current objective is justified by the available evidence.

The July 2026 pilot is published as a negative result: it produced valid SMPL-X renders while
failing to establish caption-specific motion. We keep that result visible rather than presenting
renderability as language quality.

## Public resources

| Resource | Link |
| --- | --- |
| Research portal | [signify-ai.org/research](https://www.signify-ai.org/research) |
| Publication library | [signify-ai.org/research/library](https://www.signify-ai.org/research/library) |
| Evaluation framework | [signify-ai.org/research/evaluation](https://www.signify-ai.org/research/evaluation) |
| Negative results | [signify-ai.org/research/negative-results](https://www.signify-ai.org/research/negative-results) |
| Sign2Text program | [signify-ai.org/research/sign2text](https://www.signify-ai.org/research/sign2text) |
| Text2Sign program | [signify-ai.org/research/text2sign](https://www.signify-ai.org/research/text2sign) |
| Sampled public dataset | [zahemen9900/signtalk-gh-sampled](https://huggingface.co/datasets/zahemen9900/signtalk-gh-sampled) |

The sampled dataset merges the SignTalk-GH corpus with the GSL Dictionary and samples a balanced
subset. The source corpora retain their own licenses; read the dataset card before use. A dataset
listing is not an endorsement of model accuracy.

## Publication policy

- Only findings cleared in Signify's research content manifest appear in this index.
- Raw video, licensed model payloads, checkpoints, operator workspaces, and internal review images
  are not published here.
- Every public artifact must carry a scientific role, PII/license state, and citation. Derivatives
  must remove internal clip IDs, review hashes, and operator-only annotations.
- Corrections and new releases happen on the canonical research portal. This repository mirrors the
  public index, not unpublished work.

## Citation

Cite the specific publication you rely on, or the repository as a whole. See
[`CITATION.cff`](../CITATION.cff).
