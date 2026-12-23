# Risk register

Planning estimates, not measured probabilities or expenses. Risk score = probability (0–1) × impact (1–5). Cost estimates are recovery effort unless KZT specified.

| ID | Risk | Category | P % | Impact | Score | Cost | Owner | Mitigation | Contingency |
|---|---|---|---:|---:|---:|---|---|---|---|
| R01 | PostgreSQL/model integration unavailable | Technical | 45 | 5 | 2.25 | 12 h | Adilbekuly | early fixture and health test | use approved machine |
| R02 | Weak Russian embedding | Research | 55 | 4 | 2.20 | 16 h | Tapishev | multilingual development comparisons | retain lexical control |
| R03 | Label bias/insufficient data | Research | 60 | 5 | 3.00 | 32 h | Yerkanat | independent reviews, family splits | disclose pilot limitations |
| R04 | CPU/RAM limits | Technical | 40 | 4 | 1.60 | 16 h | Tapishev | small models, exact and ANN audit | reduce workload for pilot only |
| R05 | Stale mixed vectors | Technical | 30 | 5 | 1.50 | 12 h | Adilbekuly | atomic indexing and version checks | rollback previous snapshot |
| R06 | Privacy leak | Privacy | 15 | 5 | 0.75 | 20 h | All | restrict private data, inspect staged files | remove access and follow approved response |
| R07 | Schedule or contribution gaps | Organizational | 45 | 4 | 1.80 | 24 h | All | weekly reviews and individual commits | reassign pending tasks |
| R08 | Equipment or hosting cost | Financial | 25 | 3 | 0.75 | 30,000 KZT proposed ceiling | Adilbekuly | local CPU and free open-source tools | obtain access to university machine |
| R09 | Unapproved research thresholds | Organizational | 35 | 4 | 1.40 | 8 h | Yerkanat | supervisor review before freeze | document amendment before experiments |
