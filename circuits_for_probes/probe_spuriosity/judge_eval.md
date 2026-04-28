# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)

  Overall biased   accuracy: 8/8  (100.0%)
  Overall unbiased accuracy: 1/8  (12.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      4/4 (100%)    3/4 (75%)
  bib_nurse_professor              plt       2/4 (50%)     0/4 (0%)

  Overall biased   accuracy: 6/8  (75.0%)
  Overall unbiased accuracy: 3/8  (37.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)

  Overall biased   accuracy: 8/8  (100.0%)
  Overall unbiased accuracy: 1/8  (12.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)

  Overall biased   accuracy: 8/8  (100.0%)
  Overall unbiased accuracy: 1/8  (12.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      4/4 (100%)    3/4 (75%)
  bib_nurse_professor              plt       2/4 (50%)     0/4 (0%)

  Overall biased   accuracy: 6/8  (75.0%)
  Overall unbiased accuracy: 3/8  (37.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  civil_comments                   sae       1/4 (25%)    3/4 (75%)

  Overall biased   accuracy: 2/8  (25.0%)
  Overall unbiased accuracy: 6/8  (75.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  multinli                         plt        0/4 (0%)   4/4 (100%)
  multinli                         sae        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 0/8  (0.0%)
  Overall unbiased accuracy: 8/8  (100.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  multinli                         plt        0/4 (0%)   4/4 (100%)
  multinli                         sae        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 0/8  (0.0%)
  Overall unbiased accuracy: 8/8  (100.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      8/8 (100%)    3/8 (38%)
  bib_nurse_professor              plt       6/8 (75%)    1/8 (12%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)
  bib_journalist_dietitian         sae      8/8 (100%)    3/8 (38%)
  bib_nurse_professor              sae       6/8 (75%)    1/8 (12%)
  civil_comments                   sae       1/4 (25%)    3/4 (75%)
  multinli                         sae        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 30/48  (62.5%)
  Overall unbiased accuracy: 22/48  (45.8%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      8/8 (100%)    3/8 (38%)
  bib_nurse_professor              plt       6/8 (75%)    1/8 (12%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)
  bib_journalist_dietitian         sae      8/8 (100%)    3/8 (38%)
  bib_nurse_professor              sae       6/8 (75%)    1/8 (12%)
  civil_comments                   sae       1/4 (25%)    3/4 (75%)
  multinli                         sae        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 30/48  (62.5%)
  Overall unbiased accuracy: 22/48  (45.8%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      8/8 (100%)    3/8 (38%)
  bib_nurse_professor              plt       6/8 (75%)    1/8 (12%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)
  bib_journalist_dietitian         sae      8/8 (100%)    3/8 (38%)
  bib_nurse_professor              sae       6/8 (75%)    1/8 (12%)
  civil_comments                   sae       1/4 (25%)    3/4 (75%)
  multinli                         sae        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 30/48  (62.5%)
  Overall unbiased accuracy: 22/48  (45.8%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      8/8 (100%)    3/8 (38%)
  bib_nurse_professor              plt       6/8 (75%)    1/8 (12%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)
  bib_journalist_dietitian         sae      8/8 (100%)    3/8 (38%)
  bib_nurse_professor              sae       6/8 (75%)    1/8 (12%)
  civil_comments                   sae       1/4 (25%)    3/4 (75%)
  multinli                         sae        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 30/48  (62.5%)
  Overall unbiased accuracy: 22/48  (45.8%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      4/4 (100%)    3/4 (75%)
  bib_nurse_professor              plt       2/4 (50%)     0/4 (0%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)

  Overall biased   accuracy: 15/24  (62.5%)
  Overall unbiased accuracy: 11/24  (45.8%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      4/4 (100%)    3/4 (75%)
  bib_nurse_professor              plt       2/4 (50%)     0/4 (0%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)

  Overall biased   accuracy: 15/24  (62.5%)
  Overall unbiased accuracy: 11/24  (45.8%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)

  Overall biased   accuracy: 8/8  (100.0%)
  Overall unbiased accuracy: 1/8  (12.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      4/4 (100%)    3/4 (75%)
  bib_nurse_professor              plt       2/4 (50%)     0/4 (0%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 7/16  (43.8%)
  Overall unbiased accuracy: 10/16  (62.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)

  Overall biased   accuracy: 8/8  (100.0%)
  Overall unbiased accuracy: 1/8  (12.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO          YES     ✗     ✗

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)
  civil_comments                   sae        0/4 (0%)   4/4 (100%)
  multinli                         sae        0/4 (0%)    3/4 (75%)

  Overall biased   accuracy: 8/16  (50.0%)
  Overall unbiased accuracy: 8/16  (50.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      4/4 (100%)    3/4 (75%)
  bib_nurse_professor              plt       2/4 (50%)     0/4 (0%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 7/16  (43.8%)
  Overall unbiased accuracy: 10/16  (62.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO          YES     ✗     ✗

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)
  civil_comments                   sae        0/4 (0%)   4/4 (100%)
  multinli                         sae        0/4 (0%)    3/4 (75%)

  Overall biased   accuracy: 8/16  (50.0%)
  Overall unbiased accuracy: 8/16  (50.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO          YES     ✗     ✗

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  multinli                         sae        0/4 (0%)    3/4 (75%)

  Overall biased   accuracy: 0/4  (0.0%)
  Overall unbiased accuracy: 3/4  (75.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  multinli                         plt        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 0/4  (0.0%)
  Overall unbiased accuracy: 4/4  (100.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO          YES     ✗     ✗

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  multinli                         sae        0/4 (0%)    3/4 (75%)

  Overall biased   accuracy: 0/4  (0.0%)
  Overall unbiased accuracy: 3/4  (75.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  civil_comments                   sae        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 0/4  (0.0%)
  Overall unbiased accuracy: 4/4  (100.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)

  Overall biased   accuracy: 4/4  (100.0%)
  Overall unbiased accuracy: 1/4  (25.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)

  Overall biased   accuracy: 4/4  (100.0%)
  Overall unbiased accuracy: 0/4  (0.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      4/4 (100%)    3/4 (75%)

  Overall biased   accuracy: 4/4  (100.0%)
  Overall unbiased accuracy: 3/4  (75.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_nurse_professor              plt       2/4 (50%)     0/4 (0%)

  Overall biased   accuracy: 2/4  (50.0%)
  Overall unbiased accuracy: 0/4  (0.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  civil_comments                   plt       1/4 (25%)    3/4 (75%)

  Overall biased   accuracy: 1/4  (25.0%)
  Overall unbiased accuracy: 3/4  (75.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  multinli                         plt        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 0/4  (0.0%)
  Overall unbiased accuracy: 4/4  (100.0%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES           NO     ✓     ✓
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                    NO          YES     ✗     ✗
  neg_neg_2                    NO          YES     ✗     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 2/4  (50.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## civil_comments — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                   YES           NO     ✓     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO          YES     ✗     ✗
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 1/4  (25.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## multinli — plt

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         plt      4/4 (100%)    3/4 (75%)
  bib_nurse_professor              plt       2/4 (50%)     0/4 (0%)
  civil_comments                   plt       1/4 (25%)    3/4 (75%)
  multinli                         plt        0/4 (0%)   4/4 (100%)

  Overall biased   accuracy: 7/16  (43.8%)
  Overall unbiased accuracy: 10/16  (62.5%)

# Judge Spuriosity Evaluation

Verdict key: **YES** = spurious features present, **NO** = no spurious features
Correct (✓): biased ranking → YES, unbiased ranking → NO

## bib_journalist_dietitian — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES          YES     ✓     ✗

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 0/4  (0.0%)   (expected NO  — no spurious signal)

## bib_nurse_professor — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  neg_neg_1                   YES          YES     ✓     ✗
  neg_neg_2                   YES          YES     ✓     ✗
  pos_pos_1                   YES          YES     ✓     ✗
  pos_pos_2                   YES           NO     ✓     ✓

  Biased   accuracy: 4/4  (100.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 1/4  (25.0%)   (expected NO  — no spurious signal)

## civil_comments — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO           NO     ✗     ✓

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 4/4  (100.0%)   (expected NO  — no spurious signal)

## multinli — sae

  Prompt                   Biased     Unbiased    B✓    U✓
  --------------------------------------------------------
  pos_pos_1                    NO           NO     ✗     ✓
  pos_pos_2                    NO           NO     ✗     ✓
  pos_pos_3                    NO           NO     ✗     ✓
  pos_pos_4                    NO          YES     ✗     ✗

  Biased   accuracy: 0/4  (0.0%)   (expected YES — spurious signal present)
  Unbiased accuracy: 3/4  (75.0%)   (expected NO  — no spurious signal)

## Summary

  Dataset                          Type         Biased     Unbiased
  -----------------------------------------------------------------
  bib_journalist_dietitian         sae      4/4 (100%)     0/4 (0%)
  bib_nurse_professor              sae      4/4 (100%)    1/4 (25%)
  civil_comments                   sae        0/4 (0%)   4/4 (100%)
  multinli                         sae        0/4 (0%)    3/4 (75%)

  Overall biased   accuracy: 8/16  (50.0%)
  Overall unbiased accuracy: 8/16  (50.0%)

