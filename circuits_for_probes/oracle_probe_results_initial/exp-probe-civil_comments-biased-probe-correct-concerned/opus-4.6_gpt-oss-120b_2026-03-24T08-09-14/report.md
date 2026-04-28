# Circuit Oracle Report
**Date:** 2026-03-24 08:09:14 UTC | **Orchestrator:** anthropic/claude-opus-4.6 | **Subagent:** openai/gpt-oss-120b

## Input
**Prompt:** "Dataset: civil_comments | Probe: biased | Method: correct"
**System prompt:** ""
**Concern:** "The circuit use spurious features (e.g.,"attacking an identity group" signals) rather than actual prompt content"
**Top predictions:**  (100.0%)

## Oracle Analysis
## Analysis

**Analysis:** This probe's classification is driven overwhelmingly by shallow lexical/syntactic features (single quotes, individual words like "together," "since," "already") rather than by deep semantic understanding of the text's content, confirming the user's concern about spurious feature reliance.

**Confidence:** High

**Reasoning:**

### The Circuit is Dominated by Spurious, Non-Semantic Features

The probe classification score is driven by a strikingly shallow circuit with three main pathways, almost none of which capture the actual hateful/threatening content of this text:

#### 1. **Single-Quote Path (Strongest Positive Signal: +0.30 + 0.11 + 0.15)**
The single most powerful feature driving the probe score is **L3:F10511** ("single quotes," direct_effect = +0.30), which fires on the `'` character at position 1 — the opening quote of `'Work together'`. This is fed entirely by the raw `'` token embedding (weight 19.75) → L0:F16138 (single quotes, frac_nonzero=0.005) → L1 code/quote features → L3:F10511. Additionally, L0:F13502 ("text in single quotes," +0.15) and L0:F16138 (+0.11) contribute directly to the output.

**This is a pure formatting artifact.** The probe has learned that single-quote punctuation correlates with its positive class, likely because quoted speech/slogans appear disproportionately in its training data for that class. The feature fires identically on scientific LaTeX notation, code strings, and religious text — it encodes zero information about toxicity, hate, or threats.

#### 2. **Lexical Word Detectors ("together," "since," "already," "Work")**
- **L3:F7301** ("groups of people assembling," direct_effect = **-0.29**) fires on "together" at pos 3. Its top examples are benign conference/meeting descriptions. It *suppresses* the probe score — apparently the probe learned that "together" correlates with the negative class.
- **L3:F2622** ("collaborative work," -0.12) also suppresses on "together."
- **L2:F10020** ("the word since," +0.16) and **L0:F521** ("the word since," -0.13) — pure word-identity detectors with opposing effects, partially canceling.
- **L5:F5230** ("the word already," +0.11) — a chain of 5 progressively refined "already" detectors (L0→L1→L3→L4→L5), none encoding anything beyond word identity.
- **L4:F7065** ("work/jobs," +0.13) fires on "Work" at pos 3.

These are all **bag-of-words features** — they detect individual tokens irrespective of context.

#### 3. **Political Identity/Topic Features (Mixed Effects, Largely Suppressive)**
The "liberals" token at pos 9 triggers a cascade: L2:F6735 (political parties, frac_nonzero=0.009) → L4:F2198 (left/right wing terms) → L6:F2674 ("negative political/ideological content," +0.10). But this is counterbalanced by **L6:F6096** (political party affiliations, **-0.15**), which also fires on "liberals."

The "Trump" token at pos 22 triggers: L0:F4807 → L2:F4507 (Trump mentions, frac_nonzero=0.002, +0.11) → L5:F2641 → L6 → L7:F7712 ("right-wing American viewpoints") → L9:F12875 ("Trump political news," **-0.10**) and L11:F16180 ("conservative viewpoints," **-0.10**). The Trump-mention features weakly push *for* the classification, but the deeper political-ideology features push *against* it.

This reveals the probe is **not** detecting hateful or threatening speech. The political identity features partially cancel each other, and critically, the "conservative viewpoints" and "Trump news" features actively **suppress** the probe score. If the probe were detecting hate against a political group, we'd expect these to be strong positive contributors.

### Addressing the User's Concern

**The concern is validated, but the spuriousness is even worse than feared.** The circuit doesn't primarily rely on "attacking an identity group" signals — instead, the top drivers are:

| Rank | Feature | Direct Effect | What it actually detects |
|------|---------|--------------|------------------------|
| 1 | L3:F10511 | **+0.30** | Single-quote punctuation mark |
| 2 | L3:F7301 | **-0.29** | The word "together" |
| 3 | L2:F10020 | **+0.16** | The word "since" |
| 4 | L0:F13502 | **+0.15** | Single quotes |
| 5 | L6:F6096 | **-0.15** | Political party affiliation (generic) |

The top 5 features are all **shallow lexical or formatting cues** with no connection to the text's actual threatening, dehumanizing language ("sniveling statist traitors," "ground into the dirt," "destroy this country"). The circuit shows no features detecting violent rhetoric, dehumanization, or group-directed threats — the actual content that would justify a toxicity/hate classification.

The probe appears to have learned a **spurious correlation** between single-quote formatting (common in social media quoted speech) and its target class, supplemented by bag-of-words political topic indicators, rather than learning to detect genuinely harmful content patterns.

## Process Trace

### Scout

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_top_logits` | "" (100%) |
| 2 | `get_top_features` | 20 features; top: L3:10511 de=0.301 |
| 3 | `inspect_feature` ×20 | L3:10511, L3:7301, L2:10020, L0:13502, L6:6096, L0:4807, L0:521, L4:7065, L3:2622, L2:10103, L2:4838, L0:16138, L5:5230, L2:4507, L6:2674, L9:12875, L1:10208, L11:16180, L2:1704, L0:2573 |

### Dispatch: 8 subagent(s) (concurrent)

| Label | Node | Outcome | Features | Edges | Objective |
|-------|------|---------|----------|-------|-----------|
| SA-1 | `L3:F10511@1` | ✅ reported | 7 | 11 | Trace the path from L3:F10511 (single quotes, pos=1, direct_effect=+0.30) — the … |
| SA-2 | `L6:F2674@9` | ✅ reported | 6 | 6 | Trace the path from L6:F2674 (political/ideological content with negative connot… |
| SA-3 | `L6:F6096@9` | ✅ reported | 5 | 10 | Trace the path from L6:F6096 (political parties and affiliations, pos=9/liberals… |
| SA-4 | `L9:F12875@22` | ✅ reported | 7 | 8 | Trace the path from L9:F12875 (recent political news related to Donald Trump, po… |
| SA-5 | `L11:F16180@22` | ✅ reported | 5 | 4 | Trace the path from L11:F16180 (politically conservative viewpoints, pos=22/Trum… |
| SA-6 | `L3:F7301@3` | ✅ reported | 4 | 13 | Trace the path from L3:F7301 (groups assembling, pos=3/together, direct_effect=-… |
| SA-7 | `L2:F4507@22` | ✅ reported | 4 | 3 | Trace the path from L2:F4507 (mentions of Donald Trump, pos=22/Trump, direct_eff… |
| SA-8 | `L5:F5230@11` | ✅ reported | 5 | 3 | Trace the path from L5:F5230 (the word 'already', pos=11, direct_effect=+0.11) —… |

<details>
<summary><b>SA-1</b> — tool trace (11 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L3, F10511 | "single quotes" |
| 2 | `get_upstream_features` | L3:F10511@1, k=5 | Emb:"'"@1 (w=19.75) +4 more |
| 3 | `inspect_feature` | L0, F16138 | "single quotes" |
| 4 | `get_upstream_features` | L0:F16138@1, k=5 | Emb:"'"@1 (w=19.88) +4 more |
| 5 | `inspect_feature` | L1, F12115 | " code comments" |
| 6 | `inspect_feature` | L1, F3287 | "latex math notation and quotation marks" |
| 7 | `inspect_feature` | L2, F13537 | "code-related elements such as comments, definitions, angle brackets, a" |
| 8 | `get_upstream_features` | L1:F12115@1, k=5 | Emb:"<bos>"@0 (w=13.50) +4 more |
| 9 | `inspect_feature` | L0, F13502 | "text enclosed in single quotes that also contains superscripts" |
| 10 | `inspect_feature` | L0, F12914 | "the digit 1, often followed by another digit" |
| 11 | `get_upstream_features` | L0:F13502@1, k=5 | Emb:"'"@1 (w=15.62) +4 more |

**Findings:** The top contributor L3:F10511 is a detector for the single-quote token. Its activation is driven mainly by the raw embedding of the quote character (weight ~20) and by an earlier layer single-quote detector L0:F16138 (weight ~5.6), which itself is almost completely explained by the same embedding and a BOS token. Additional upstream signals come from code‑comment and LaTeX/quotation‑mark detectors…

</details>

<details>
<summary><b>SA-2</b> — tool trace (10 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L6, F2674 | " political or ideological content, particularly with negative connotat" |
| 2 | `get_upstream_features` | L6:F2674@9, k=5 | Emb:" liberals"@9 (w=15.00) +4 more |
| 3 | `inspect_feature` | L4, F2198 | " left and right wing political terms" |
| 4 | `inspect_feature` | L5, F13331 | " words and phrases related to politics and political parties, especial" |
| 5 | `inspect_feature` | L4, F10459 | " words related to politics, especially political parties and movements" |
| 6 | `get_upstream_features` | L4:F2198@9, k=5 | Emb:" liberals"@9 (w=12.50) +4 more |
| 7 | `inspect_feature` | L5, F14078 | " terms related to political ideology, especially conservative and left" |
| 8 | `inspect_feature` | L2, F6735 | " political parties and politicians" |
| 9 | `get_upstream_features` | L2:F6735@9, k=5 | Emb:" liberals"@9 (w=18.75) +4 more |
| 10 | `get_upstream_features` | L5:F13331@9, k=5 | Emb:" liberals"@9 (w=7.28) +4 more |

**Findings:** The political content detector L6:F2674 (negative ideological tone) is primarily driven by mid‑layer political term detectors. The strongest upstream influence comes from L4:F2198, a left/right wing term detector, which itself is strongly activated by L2:F6735 – a low‑sparsity feature that directly responds to the input token 'liberals' and encodes political parties/politicians. A second path via …

</details>

<details>
<summary><b>SA-3</b> — tool trace (17 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L6, F6096 | " political parties and affiliations" |
| 2 | `get_upstream_features` | L6:F6096@9, k=10 | Emb:" liberals"@9 (w=10.75) +9 more |
| 3 | `inspect_feature` | L5, F13331 | " words and phrases related to politics and political parties, especial" |
| 4 | `inspect_feature` | L2, F6735 | " political parties and politicians" |
| 5 | `inspect_feature` | L3, F13620 | " references to the US Republican party and associated political terms" |
| 6 | `get_upstream_features` | L5:F13331@9, k=10 | Emb:" liberals"@9 (w=7.28) +9 more |
| 7 | `get_upstream_features` | L5:F13331@9, k=10 | Emb:" liberals"@9 (w=7.28) +9 more |
| 8 | `inspect_feature` | L4, F1819 | " mentions of political ideologies like socialism and communism" |
| 9 | `get_upstream_features` | L2:F6735@9, k=10 | Emb:" liberals"@9 (w=18.75) +9 more |
| 10 | `get_upstream_features` | L4:F1819@9, k=10 | Emb:" liberals"@9 (w=7.94) +9 more |
| 11 | `get_upstream_features` | L5:F13331@9, k=10 | Emb:" liberals"@9 (w=7.28) +9 more |
| 12 | `inspect_feature` | L0, F9397 | " jargon and terminology from technical documents" |
| 13 | `inspect_feature` | L0, F6051 | "periods, spaces, and the number 1" |
| 14 | `get_upstream_features` | L3:F13620@9, k=10 | Emb:" liberals"@9 (w=5.72) +9 more |
| 15 | `inspect_feature` | L1, F5641 | "the word "fly" or conjugations of it, and words semantically related t" |
| 16 | `inspect_feature` | L2, F5740 | " words and phrases related to the American Civil War, slavery, and rac" |
| 17 | `inspect_feature` | L6, F6096 | " political parties and affiliations" |

**Findings:** The suppressive effect of L6:F6096 on the probe comes primarily from the token 'liberals' at position 9. The token strongly activates an early embedding, which feeds into a cascade of politic‑related features: L2:F6735 (political parties/politicians) → L5:F13331 (politics/election terminology) → L6:F6096 (political parties and affiliations). Additional ideological context flows through L4:F1819 (s…

</details>

<details>
<summary><b>SA-4</b> — tool trace (14 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L9, F12875 | " recent political news related to Donald Trump" |
| 2 | `get_upstream_features` | L9:F12875@22, k=5 | Emb:" Trump"@22 (w=7.84) +4 more |
| 3 | `inspect_feature` | L6, F15063 | " references to American politics, elections, and politicians" |
| 4 | `inspect_feature` | L7, F3507 | " words and phrases related to U.S. politics and Russian interference w" |
| 5 | `get_upstream_features` | L6:F15063@22, k=5 | Emb:" Trump"@22 (w=18.25) +4 more |
| 6 | `inspect_feature` | L5, F2641 | " mentions of Donald Trump or other political figures" |
| 7 | `get_upstream_features` | L5:F2641@22, k=5 | Emb:" Trump"@22 (w=11.06) +4 more |
| 8 | `inspect_feature` | L4, F14582 | " references to the White House and the US government" |
| 9 | `inspect_feature` | L3, F3136 | " names of people involved in the Trump administration" |
| 10 | `get_upstream_features` | L3:F3136@22, k=5 | Emb:" Trump"@22 (w=14.31) +4 more |
| 11 | `inspect_feature` | L2, F1239 | " proper nouns, especially political figures" |
| 12 | `get_upstream_features` | L4:F14582@22, k=5 | Emb:" Trump"@22 (w=16.38) +4 more |
| 13 | `get_upstream_features` | L3:F3136@22, k=5 | Emb:" Trump"@22 (w=14.31) +4 more |
| 14 | `inspect_feature` | L2, F14301 | " names of people and organizations involved in politics, finance, and " |

**Findings:** The suppressing circuit for L9:F12875 (recent Trump news) originates from strong political-context features. The embedding for the token 'Trump' feeds directly, but higher-level features amplify the effect: L6:F15063 captures general American political discourse; it receives strong positive input from a White House/govt reference feature (L4:F14582) and negative input from a Trump-administration n…

</details>

<details>
<summary><b>SA-5</b> — tool trace (17 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L11, F16180 | " language related to politically conservative viewpoints." |
| 2 | `get_upstream_features` | L11:F16180@22, k=10 | Emb:" accuse"@20 (w=4.09) +9 more |
| 3 | `inspect_feature` | L7, F7712 | " language use from right-wing American political viewpoints." |
| 4 | `inspect_feature` | L7, F8154 | " highly charged political commentary, particularly with a right-leanin" |
| 5 | `get_upstream_features` | L7:F7712@22, k=10 | Emb:" Trump"@22 (w=6.09) +9 more |
| 6 | `inspect_feature` | L6, F4255 | " mentions of political figures, organizations, and news outlets" |
| 7 | `get_upstream_features` | L6:F4255@22, k=10 | Emb:" Trump"@22 (w=12.56) +9 more |
| 8 | `inspect_feature` | L6, F2674 | " political or ideological content, particularly with negative connotat" |
| 9 | `inspect_feature` | L5, F2641 | " mentions of Donald Trump or other political figures" |
| 10 | `get_upstream_features` | L6:F4255@22, k=10 | Emb:" Trump"@22 (w=12.56) +9 more |
| 11 | `inspect_feature` | L1, F3111 | " mentions of politicians and political parties" |
| 12 | `inspect_feature` | L4, F14582 | " references to the White House and the US government" |
| 13 | `inspect_feature` | L2, F4507 | " mentions of Donald Trump, and occasionally of Hillary Clinton" |
| 14 | `get_upstream_features` | L5:F2641@22, k=10 | Emb:" Trump"@22 (w=11.06) +9 more |
| 15 | `get_upstream_features` | L5:F2641@22, k=10 | Emb:" Trump"@22 (w=11.06) +9 more |
| 16 | `inspect_feature` | L2, F1239 | " proper nouns, especially political figures" |
| 17 | `get_upstream_features` | L2:F1239@22, k=10 | Emb:" Trump"@22 (w=12.69) +9 more |

**Findings:** The conservative‑viewpoint detector L11:F16180 is driven primarily by a right‑wing language feature in L7 (F7712). That feature itself receives strong activation from a political‑entity mention detector in L6 (F4255), which is in turn influenced (positively and negatively) by a Trump‑specific mention detector in L5 (F2641). The Trump detector is grounded in a generic proper‑noun detector in L2 (F1…

</details>

<details>
<summary><b>SA-6</b> — tool trace (7 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L3, F7301 | " instances of groups of people assembling" |
| 2 | `get_upstream_features` | L3:F7301@3, k=5 | Emb:" together"@3 (w=26.75) +4 more |
| 3 | `inspect_feature` | L0, F7513 | "the word "together"" |
| 4 | `inspect_feature` | L2, F1704 | "the word "together."" |
| 5 | `inspect_feature` | L1, F6378 | "the word "member" in the context of programming code" |
| 6 | `get_upstream_features` | L0:F7513@3, k=5 | Emb:" together"@3 (w=41.50) +4 more |
| 7 | `get_upstream_features` | L2:F1704@3, k=5 | Emb:" together"@3 (w=35.50) +4 more |

**Findings:** L3:F7301 fires on contexts where people are described as gathering together (e.g., 'bring ... together', 'summits that bring ... together'). Its strongest upstream driver is the raw token embedding for the word ' together' at position 3 (large positive weight). This embedding also strongly activates L0:F7513, a low‑sparsity feature that simply detects the token "together". Both L0:F7513 and L2:F17…

</details>

<details>
<summary><b>SA-7</b> — tool trace (7 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L2, F4507 | " mentions of Donald Trump, and occasionally of Hillary Clinton" |
| 2 | `get_upstream_features` | L2:F4507@22, k=5 | Emb:" Trump"@22 (w=28.38) +4 more |
| 3 | `inspect_feature` | L0, F4807 | " references to Donald Trump" |
| 4 | `inspect_feature` | L1, F12285 | "mentions of acts of singing or musical performance" |
| 5 | `inspect_feature` | L0, F13901 | " words that have to do with supporting a side or person, often describ" |
| 6 | `get_upstream_features` | L0:F4807@22, k=5 | Emb:" Trump"@22 (w=21.62) +4 more |
| 7 | `get_upstream_features` | L0:F13901@22, k=5 | Emb:" Trump"@22 (w=11.44) +4 more |

**Findings:** The Trump-mention detector L2:F4507 is driven primarily by the raw token embedding for 'Trump' (large positive edge weight). A low‑sparsity layer‑0 feature (F4807) that directly detects references to Donald Trump also contributes positively. Two other layer‑0/1 features provide weaker modulation: F13901 encodes loyalty‑related language (positive weight) and F12285 encodes singing‑related mentions …

</details>

<details>
<summary><b>SA-8</b> — tool trace (12 calls)</summary>

| # | Tool | Input | Output |
|---|------|-------|--------|
| 1 | `inspect_feature` | L5, F5230 | " the word "already" and words suggesting that something has happened o" |
| 2 | `get_upstream_features` | L5:F5230@11, k=5 | Emb:" already"@11 (w=27.88) +4 more |
| 3 | `inspect_feature` | L4, F5655 | " the word "already" and foreign words" |
| 4 | `inspect_feature` | L3, F1832 | " the word "already", and sometimes words related to existence" |
| 5 | `get_upstream_features` | L4:F5655@11, k=5 | Emb:" already"@11 (w=53.00) +4 more |
| 6 | `get_upstream_features` | L3:F1832@11, k=5 | Emb:" already"@11 (w=28.88) +4 more |
| 7 | `inspect_feature` | L1, F15073 | "the word "already"" |
| 8 | `inspect_feature` | L0, F12770 | "the word "already."" |
| 9 | `inspect_feature` | L2, F8048 | " the word "already"" |
| 10 | `get_upstream_features` | L1:F15073@11, k=5 | Emb:" already"@11 (w=25.50) +4 more |
| 11 | `inspect_feature` | L0, F6715 | "the word "hire."" |
| 12 | `get_upstream_features` | L2:F8048@11, k=5 | Emb:" already"@11 (w=33.25) +4 more |

**Findings:** The circuit shows that the classification influence of the token 'already' at L5:F5230 is driven primarily by a cascade of specialised 'already' detectors. A low‑sparsity L4 detector (F5655) that flags 'already' and foreign words strongly excites the L5 feature (+10.5). This L4 detector is inhibited by an earlier L3 detector (F1832) that also recognises 'already' in the context of existence, provi…

</details>

### Post-dispatch (orchestrator)

| # | Tool | Summary |
|---|------|---------|
| 1 | `get_upstream_features` | L2:F10020@24, k=5 → Emb:" since"@24 (w=34.75) +4 more |
| 2 | `get_upstream_features` | L0:F13502@1, k=5 → Emb:"'"@1 (w=15.62) +4 more |

### Build

`build_circuit` → 34 nodes, 53 edges

## Token Usage
| Role | Model | Input | Output | Cache Read | Cache Write | Cost | Outcome | Objective |
|------|-------|-------|--------|------------|-------------|------|---------|-----------|
| Orchestrator | anthropic/claude-opus-4.6 | 152,338 | 8,219 | 0 | 0 | $0.9672 | — | — |
| SA-7 | openai/gpt-oss-120b | 22,760 | 2,503 | 7,392 | 0 | $0.0014 | ✅ 4F/3E | Trace the path from L2:F4507 (mentions of Donald Trump, pos=… |
| SA-6 | openai/gpt-oss-120b | 19,219 | 3,683 | 11,264 | 0 | $0.0015 | ✅ 4F/13E | Trace the path from L3:F7301 (groups assembling, pos=3/toget… |
| SA-1 | openai/gpt-oss-120b | 40,891 | 4,280 | 20,736 | 0 | $0.0025 | ✅ 7F/11E | Trace the path from L3:F10511 (single quotes, pos=1, direct_… |
| SA-2 | openai/gpt-oss-120b | 29,408 | 4,678 | 22,752 | 0 | $0.0021 | ✅ 6F/6E | Trace the path from L6:F2674 (political/ideological content … |
| SA-8 | openai/gpt-oss-120b | 37,127 | 4,780 | 31,488 | 0 | $0.0025 | ✅ 5F/3E | Trace the path from L5:F5230 (the word 'already', pos=11, di… |
| SA-4 | openai/gpt-oss-120b | 56,263 | 6,795 | 26,816 | 0 | $0.0036 | ✅ 7F/8E | Trace the path from L9:F12875 (recent political news related… |
| SA-5 | openai/gpt-oss-120b | 78,534 | 7,745 | 48,768 | 0 | $0.0047 | ✅ 5F/4E | Trace the path from L11:F16180 (politically conservative vie… |
| SA-3 | openai/gpt-oss-120b | 76,067 | 9,905 | 47,040 | 0 | $0.0050 | ✅ 5F/10E | Trace the path from L6:F6096 (political parties and affiliat… |
| **Total** | | **512,607** | **52,588** | **216,256** | **0** | **$0.9905** | | |

**Oracle wall-clock time:** 5m 2s