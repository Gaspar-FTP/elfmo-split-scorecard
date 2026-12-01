# Research notes

Working notes written while designing the Split Scorecard, dated 1 December 2026. They summarise public sources only: papers, preprints, vendor documentation and legal texts, each linked where it is used. Many of the papers are 2026 preprints that nobody has reproduced yet; each note lists what it could not verify. None of this is legal advice.

The notes were written before the design was fixed. Where a note's "What this means for our tool" section differs from [`concept.md`](../concept.md) or the [file contract](../file-contract.md) (for example on the harness, the number of ways to split, or file names), the concept and the contract are what we propose now.

| Note | Topic |
|---|---|
| [01](01-privacy-task-splitting.md) | Privacy-preserving task splitting between local and cloud models, and how leakage is measured |
| [02](02-cost-speed-architectures.md) | Cost and speed: cascades, routers, gates and mixed-model agents |
| [03](03-automatic-architecture-design-and-evaluation.md) | Automatic architecture design and evaluation: prior art and gaps |
| [04](04-provider-switching-sovereignty-governance.md) | Provider switching, sovereignty and AI governance (EU AI Act, GDPR, portability) |
| [05](05-hackathon-fit.md) | Hackathon fit: what can be built and shown in two days |
| [06](06-federated-vs-server.md) | "Federated" vs "server": terms, evidence and a fair scoresheet |
| [08-model-facts.json](08-model-facts.json) | Fact-card data for a set of models (operator, weights, licence, where it can run, retention), checked 2026-12-01 |
| [09](09-on-device-time.md) | Estimating on-device time, memory and energy from published numbers (the suggest step's device estimate) |
| [10](10-cascades-and-routing-prior-art.md) | Prior art for cascades and routing |
| [11](11-small-sample-thresholds.md) | What the suggest step can honestly conclude from a few hundred cases: bounds, thresholds, held-out halves |
| [13](13-device-time-tables.md) | Published device speed numbers for two demo device profiles |

Notes 07 (kit models and prices) and 12 are not published. Prices change often; check them at the source before relying on any figure here.
