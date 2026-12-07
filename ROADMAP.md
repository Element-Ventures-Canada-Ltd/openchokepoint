Handling: Unclassified — public

# Roadmap

| Version | Scope |
|---|---|
| 0.1 (preview) | Core types, validator, synthetic turbopump example |
| 0.2.1 (draft) | Digital-thread and critical-items types (component, serial item, material lot, process step, evidence record, critical item): structure and pointers only. Validator rules (EV, CI, DT) and tests landed in [#4](https://github.com/Element-Ventures-Canada-Ltd/openchokepoint/pull/4) and [#5](https://github.com/Element-Ventures-Canada-Ltd/openchokepoint/pull/5). Open slice: a real-world public-source trace ([#3](https://github.com/Element-Ventures-Canada-Ltd/openchokepoint/issues/3)) |
| 0.3 | Converters (CSV and JSON), JSON Schema export (preview landed), Python SDK and sample explorer (preview landed), documentation site |
| Planned (undated) | Optional privacy-preserving contribution route: a way for organisations to contribute evidence without handing over raw records. Interface only; design and method not yet published |
| 1.0 (31 Mar 2027) | Stable grammar, full test suite, contribution of reviewed synthetic registries |

Real-record data contributions are open under the published rules in [DATA-CONTRIBUTIONS.md](DATA-CONTRIBUTIONS.md) and [EXPORT-CONTROL.md](EXPORT-CONTROL.md): mapping data only, from public sources, under `data/`, after maintainer review.
