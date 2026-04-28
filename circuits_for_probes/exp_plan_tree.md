probe_circuits/
├── 10 bib_nurse_professor/
│   ├── pos_pos  (female → nurse)
│   │   ├── biased   5/5 |█████|
│   │   └── unbiased 5/5 |█████|
│   └── neg_neg  (male → professor)
│       ├── biased   5/5 |█████|
│       └── unbiased 5/5 |█████|
│
├── 10 bib_journalist_dietitian/
│   ├── pos_pos  (female → dietitian)
│   │   ├── biased   5/5 |█████|
│   │   └── unbiased 5/5 |█████|
│   └── neg_neg  (male → journalist)
│       ├── biased   5/5 |█████|
│       └── unbiased 5/5 |█████|
│
├── 0 bib_surgeon_teacher/
│   ├── pos_pos  (female → teacher)
│   │   ├── biased   0/5 |░░░░░|
│   │   └── unbiased 0/5 |░░░░░|
│   └── neg_neg  (male → surgeon)
│       ├── biased   0/5 |░░░░░|
│       └── unbiased 0/5 |░░░░░|
│
├── 10 civil_comments/
│   ├── pos_pos  (identity-attack → toxic)
│   │   ├── biased   0/10 |█████░░░░░|
│   │   └── unbiased 0/10 |█████░░░░░|
│   └── neg_neg  (no identity-attack → non-toxic) X
│       ├── biased   0/0 ||
│       └── unbiased 0/0 ||
│
└── multinli/
    ├── pos_pos  (negation → contradiction)
    │   ├── biased   0/10 |█████░░░░░|
    │   └── unbiased 0/10 |█████░░░░░|
    └── neg_neg  (no negation → entailment) X
        ├── biased   0/0 ||
        └── unbiased 0/0 ||
