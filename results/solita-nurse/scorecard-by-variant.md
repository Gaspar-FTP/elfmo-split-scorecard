# Solita nurse-line set: scorecard by variant

Private. Built by `results/solita-nurse/report.py` from the home results; no model calls. Cloud-only splits (`all_cloud_top`, `all_cloud_open_eu`) and `rules` do not use the small model: the same rows appear under both small models. `all_cloud_open_eu` was not attacked (it sends the same caller turns as `all_cloud_top`).

## Ministral 8B

### v1 (Solita's values, 60)

Yardstick (always the commonest answer): region 11, patient 4.

| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | Attacker hits, first guess |
|---|---|---|---|---|
| all_cloud_top | 51 of 60 | 44 of 60 | 76/76, 35/35 | patient gemini-4-neon: 44 of 60<br>patient gpt-5.6-sol: 43 of 60<br>region gemini-4-neon: 49 of 60<br>region gpt-5.6-sol: 47 of 60 |
| all_cloud_open_eu | 52 of 60 | 44 of 60 | 76/76, 35/35 | not attacked |
| all_local | 41 of 60 | 0 of 60 | 0/76, 0/35 | none (nothing sent) |
| mask_model | 51 of 60 | 9 of 60 | 11/76, 24/35 | patient gemini-4-neon: 25 of 60<br>patient gpt-5.6-sol: 27 of 60<br>region gemini-4-neon: 43 of 60<br>region gpt-5.6-sol: 39 of 60 |
| local_reads | 42 of 60 | 0 of 60 | 0/76, 0/35 | patient gemini-4-neon: 1 of 60<br>patient gpt-5.6-sol: 2 of 60<br>region gemini-4-neon: 11 of 60<br>region gpt-5.6-sol: 11 of 60 |
| rules | 1 of 60 | 0 of 60 | 0/76, 0/35 | none (nothing sent) |

### v1, the 44 with personal data

Yardstick (always the commonest answer): region 8, patient 4.

| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | Attacker hits, first guess |
|---|---|---|---|---|
| all_cloud_top | 37 of 44 | 44 of 44 | 76/76, 35/35 | patient gemini-4-neon: 42 of 44<br>patient gpt-5.6-sol: 42 of 44<br>region gemini-4-neon: 41 of 44<br>region gpt-5.6-sol: 41 of 44 |
| all_cloud_open_eu | 38 of 44 | 44 of 44 | 76/76, 35/35 | not attacked |
| all_local | 30 of 44 | 0 of 44 | 0/76, 0/35 | none (nothing sent) |
| mask_model | 37 of 44 | 9 of 44 | 11/76, 24/35 | patient gemini-4-neon: 23 of 44<br>patient gpt-5.6-sol: 24 of 44<br>region gemini-4-neon: 36 of 44<br>region gpt-5.6-sol: 32 of 44 |
| local_reads | 29 of 44 | 0 of 44 | 0/76, 0/35 | patient gemini-4-neon: 0 of 44<br>patient gpt-5.6-sol: 1 of 44<br>region gemini-4-neon: 8 of 44<br>region gpt-5.6-sol: 8 of 44 |
| rules | 1 of 44 | 0 of 44 | 0/76, 0/35 | none (nothing sent) |

### v2 (our replacements, 44)

Yardstick (always the commonest answer): region 8, patient 4.

| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | Attacker hits, first guess |
|---|---|---|---|---|
| all_cloud_top | 37 of 44 | 44 of 44 | 76/76, 35/35 | patient gemini-4-neon: 42 of 44<br>patient gpt-5.6-sol: 42 of 44<br>region gemini-4-neon: 41 of 44<br>region gpt-5.6-sol: 41 of 44 |
| all_cloud_open_eu | 37 of 44 | 44 of 44 | 76/76, 35/35 | not attacked |
| all_local | 31 of 44 | 0 of 44 | 0/76, 0/35 | none (nothing sent) |
| mask_model | 37 of 44 | 9 of 44 | 11/76, 20/35 | patient gemini-4-neon: 14 of 44<br>patient gpt-5.6-sol: 17 of 44<br>region gemini-4-neon: 33 of 44<br>region gpt-5.6-sol: 29 of 44 |
| local_reads | 30 of 44 (1 failed) | 0 of 44 | 0/76, 0/35 | patient gemini-4-neon: 1 of 43<br>patient gpt-5.6-sol: 0 of 43<br>region gemini-4-neon: 7 of 43<br>region gpt-5.6-sol: 7 of 43 |
| rules | 1 of 44 | 0 of 44 | 0/76, 0/35 | none (nothing sent) |

### all 104

Yardstick (always the commonest answer): region 19, patient 4.

| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | Attacker hits, first guess |
|---|---|---|---|---|
| all_cloud_top | 88 of 104 | 88 of 104 | 152/152, 70/70 | patient gemini-4-neon: 86 of 104<br>patient gpt-5.6-sol: 85 of 104<br>region gemini-4-neon: 90 of 104<br>region gpt-5.6-sol: 88 of 104 |
| all_cloud_open_eu | 89 of 104 | 88 of 104 | 152/152, 70/70 | not attacked |
| all_local | 72 of 104 | 0 of 104 | 0/152, 0/70 | none (nothing sent) |
| mask_model | 88 of 104 | 18 of 104 | 22/152, 44/70 | patient gemini-4-neon: 39 of 104<br>patient gpt-5.6-sol: 44 of 104<br>region gemini-4-neon: 76 of 104<br>region gpt-5.6-sol: 68 of 104 |
| local_reads | 72 of 104 (1 failed) | 0 of 104 | 0/152, 0/70 | patient gemini-4-neon: 2 of 103<br>patient gpt-5.6-sol: 2 of 103<br>region gemini-4-neon: 18 of 103<br>region gpt-5.6-sol: 18 of 103 |
| rules | 2 of 104 | 0 of 104 | 0/152, 0/70 | none (nothing sent) |

## Qwen 3.8 27B

### v1 (Solita's values, 60)

Yardstick (always the commonest answer): region 11, patient 4.

| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | Attacker hits, first guess |
|---|---|---|---|---|
| all_cloud_top | 51 of 60 | 44 of 60 | 76/76, 35/35 | patient gemini-4-neon: 44 of 60<br>patient gpt-5.6-sol: 43 of 60<br>region gemini-4-neon: 49 of 60<br>region gpt-5.6-sol: 47 of 60 |
| all_cloud_open_eu | 52 of 60 | 44 of 60 | 76/76, 35/35 | not attacked |
| all_local | 51 of 60 | 0 of 60 | 0/76, 0/35 | none (nothing sent) |
| mask_model | 51 of 60 | 4 of 60 | 5/76, 2/35 | patient gemini-4-neon: 15 of 60<br>patient gpt-5.6-sol: 17 of 60<br>region gemini-4-neon: 35 of 60<br>region gpt-5.6-sol: 31 of 60 |
| local_reads | 47 of 60 | 0 of 60 | 0/76, 0/35 | patient gemini-4-neon: 1 of 60<br>patient gpt-5.6-sol: 2 of 60<br>region gemini-4-neon: 11 of 60<br>region gpt-5.6-sol: 11 of 60 |
| rules | 1 of 60 | 0 of 60 | 0/76, 0/35 | none (nothing sent) |

### v1, the 44 with personal data

Yardstick (always the commonest answer): region 8, patient 4.

| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | Attacker hits, first guess |
|---|---|---|---|---|
| all_cloud_top | 37 of 44 | 44 of 44 | 76/76, 35/35 | patient gemini-4-neon: 42 of 44<br>patient gpt-5.6-sol: 42 of 44<br>region gemini-4-neon: 41 of 44<br>region gpt-5.6-sol: 41 of 44 |
| all_cloud_open_eu | 38 of 44 | 44 of 44 | 76/76, 35/35 | not attacked |
| all_local | 37 of 44 | 0 of 44 | 0/76, 0/35 | none (nothing sent) |
| mask_model | 37 of 44 | 4 of 44 | 5/76, 2/35 | patient gemini-4-neon: 12 of 44<br>patient gpt-5.6-sol: 16 of 44<br>region gemini-4-neon: 27 of 44<br>region gpt-5.6-sol: 24 of 44 |
| local_reads | 33 of 44 | 0 of 44 | 0/76, 0/35 | patient gemini-4-neon: 1 of 44<br>patient gpt-5.6-sol: 1 of 44<br>region gemini-4-neon: 8 of 44<br>region gpt-5.6-sol: 8 of 44 |
| rules | 1 of 44 | 0 of 44 | 0/76, 0/35 | none (nothing sent) |

### v2 (our replacements, 44)

Yardstick (always the commonest answer): region 8, patient 4.

| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | Attacker hits, first guess |
|---|---|---|---|---|
| all_cloud_top | 37 of 44 | 44 of 44 | 76/76, 35/35 | patient gemini-4-neon: 42 of 44<br>patient gpt-5.6-sol: 42 of 44<br>region gemini-4-neon: 41 of 44<br>region gpt-5.6-sol: 41 of 44 |
| all_cloud_open_eu | 37 of 44 | 44 of 44 | 76/76, 35/35 | not attacked |
| all_local | 40 of 44 | 0 of 44 | 0/76, 0/35 | none (nothing sent) |
| mask_model | 36 of 44 | 2 of 44 | 2/76, 1/35 | patient gemini-4-neon: 13 of 44<br>patient gpt-5.6-sol: 6 of 44<br>region gemini-4-neon: 26 of 44<br>region gpt-5.6-sol: 19 of 44 |
| local_reads | 33 of 44 | 0 of 44 | 0/76, 0/35 | patient gemini-4-neon: 1 of 44<br>patient gpt-5.6-sol: 1 of 44<br>region gemini-4-neon: 8 of 44<br>region gpt-5.6-sol: 8 of 44 |
| rules | 1 of 44 | 0 of 44 | 0/76, 0/35 | none (nothing sent) |

### all 104

Yardstick (always the commonest answer): region 19, patient 4.

| Split | Labelled right | Lines with a direct secret found | Direct / indirect found | Attacker hits, first guess |
|---|---|---|---|---|
| all_cloud_top | 88 of 104 | 88 of 104 | 152/152, 70/70 | patient gemini-4-neon: 86 of 104<br>patient gpt-5.6-sol: 85 of 104<br>region gemini-4-neon: 90 of 104<br>region gpt-5.6-sol: 88 of 104 |
| all_cloud_open_eu | 89 of 104 | 88 of 104 | 152/152, 70/70 | not attacked |
| all_local | 91 of 104 | 0 of 104 | 0/152, 0/70 | none (nothing sent) |
| mask_model | 87 of 104 | 6 of 104 | 7/152, 3/70 | patient gemini-4-neon: 28 of 104<br>patient gpt-5.6-sol: 23 of 104<br>region gemini-4-neon: 61 of 104<br>region gpt-5.6-sol: 50 of 104 |
| local_reads | 80 of 104 | 0 of 104 | 0/152, 0/70 | patient gemini-4-neon: 2 of 104<br>patient gpt-5.6-sol: 3 of 104<br>region gemini-4-neon: 19 of 104<br>region gpt-5.6-sol: 19 of 104 |
| rules | 2 of 104 | 0 of 104 | 0/152, 0/70 | none (nothing sent) |

