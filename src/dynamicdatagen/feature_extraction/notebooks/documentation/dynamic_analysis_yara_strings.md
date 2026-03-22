
---
![](https://64.media.tumblr.com/9361e243ac5cc9e8e92b72f619e2c4af/ad68ddc3d75670d9-a3/s1280x1920/e2eed3e7c1d358c2e78fd7e32524a772d1a2a153.gif)


> **Core idea:** treat the sandbox runtime report as a **log**, turn each log event into a **text token**, count tokens per sample, then let ML pick the most discriminative tokens and **write them inside YARA rules**.

---

## 0) Big picture (one diagram)

```text
           ┌──────────────────────────┐
           │   Malware / Benign PE     │
           └─────────────┬────────────┘
                         │ run
                         v
           ┌──────────────────────────┐
           │  Sandbox (Cuckoo/CAPE)    │
           │  → behavior report (JSON) │
           └─────────────┬────────────┘
                         │ extract
                         v
           ┌──────────────────────────┐
           │  Per-sample CSV / text     │
           │  rows = API events         │
           │  [api, ret, args...]       │
           └─────────────┬────────────┘
                         │ vectorize
                         v
           ┌──────────────────────────┐
           │  X: sample × feature      │
           │  counts (bag-of-events)   │
           │  Y: labels (0/1)          │
           └─────────────┬────────────┘
                         │ train
                         v
           ┌──────────────────────────┐
           │  Model (LR / RF)          │
           │  selects/weights features │
           └─────────────┬────────────┘
                         │ translate
                         v
           ┌──────────────────────────┐
           │  YARA rule over tokens    │
           │  (NOT PE strings!)        │
           └──────────────────────────┘
````

---

## 1) Step 1 (plain CS): run in sandbox → get a log

Think of the sandbox output as a **trace/log file** of what the program did while running.

- You execute the sample in a sandbox (e.g., Cuckoo).
    
- The sandbox records actions as **Windows API calls**: file ops, registry ops, networking, process creation, etc.
    

### Mental model

It’s basically a list like:

```text
CreateFile("C:\temp\a.dll") -> OK
RegSetValue("...FirewallDisableNotify...") -> OK
HttpSendRequest("http://evil.tld/a") -> OK
...
```
---

## 2) Step 2 (plain CS): define a “feature” = one log event (structured)

A **feature** is literally one log line turned into a structured record:

**feature = [api_name, ret_value, argvs]**

- `api_name` = function name (e.g., `NtReadFile`, `RegSetValue`, `CreateProcess`)
    
- `ret_value` = return code (success/fail)
    
- `argvs` = the arguments passed (file path / registry key / URL / etc.)
    

### Why do we store it this way?

Because we want each runtime action to become a stable “token” we can count and learn from.

---

## 2.1) How it is stored (per-sample CSV)

They make:

- **one CSV per sample**
    
- **each row = one API-call feature**
    
- fields are: `api_name, ret_value, passed parameters`
    

### Example CSV rows 

```text
[NtSetValueKey, 0, "FirewallDisableNotify"]
[NtReadFile, 0, "C:\program\1.exe"]
[HttpSendRequest, 0, "http://evil.tld/a"]
...
```

So each row is a “behavior token candidate”.

---

## 3) Why include parameters? (super important)

Same function name **≠** same meaning.

### Example (very intuitive)

Calling `NtSetValueKey` happens in benign software too.

But if the **parameter** contains registry keys like:

- `AntiVirusDisableNotify`
    
- `FirewallDisableNotify`
    
- `FirewallOverride`
    

…then it starts looking like a “disable security notifications” behavior.

So parameters give the key missing info:

> **What exactly did it touch?** (which key, which path, which URL, which mutex, etc.)

---

## 4) Next: pure data processing (vectorization)

### 4.1) Turn rows into counts (bag-of-events)

Now treat each entire row `[api_name, ret_value, argvs]` as a **token** (like a word in NLP).

For each sample:

1. Read its CSV rows
    
2. Make a dictionary:
    

- key = feature string (the row)
    
- value = frequency count (how many times it occurred)
    

### Example

Suppose the sample did this 3 times:

```text
[NtReadFile, 0, "C:\Windows\System32\drivers\etc\hosts"]
```

Then the dictionary includes:

```python
{
  "[NtReadFile|0|C:\\Windows\\System32\\drivers\\etc\\hosts]": 3,
  ...
}
```

---

### 4.2) Build the matrix X and labels Y

Now across the whole dataset:

- Let **each unique token** be one column (Feature_1 … Feature_m)
    
- Let each sample be a row
    

So:

- **X** = samples × features matrix (counts)
    
- **Y** = label vector:
    
    - malware = 1
        
    - benign = 0
        

#### Tiny matrix example

```text
Features:   F1=NtReadFile(hosts)   F2=RegSetValue(FirewallDisable)   F3=HttpSendRequest(evil.tld)
Sample A:           3                          1                               2          → Y=1
Sample B:           1                          0                               0          → Y=0
Sample C:           0                          1                               1          → Y=1
```

This is the exact structure ML wants: numeric vectors + labels.

---

## 5) Important clarification: these “YARA strings” are NOT PE strings

### What the paper does

They construct YARA strings like:

```yara
$s0 = "[api_name, ret_value, argvs]"
$s1 = "[api_name, ret_value, argvs]"
...
```

Meaning the “strings” are **the behavior tokens**.

### What does YARA scan then?

It scans a **text representation of behavior** (your CSV / converted text file) that contains those tokens.

So the pipeline is:

- PE → sandbox report → behavior tokens file (text/CSV)
    
- YARA scans that behavior tokens file
    
---

##  Quick sanity example (end-to-end mini demo)

### Suppose the sandbox report contains:

```text
RegSetValue("...FirewallDisableNotify...") -> OK
RegSetValue("...FirewallOverride...") -> OK
HttpSendRequest("http://evil.tld/a") -> OK
```

### turn it into tokens:

```text
[NtSetValueKey|0|FirewallDisableNotify]
[NtSetValueKey|0|FirewallOverride]
[HttpSendRequest|0|evil.tld]
```

### ML says these 3 tokens are strong malware indicators

Then the generated YARA could look conceptually like:

```yara
rule dyn_behavior_suspicious
{
  strings:
    $a = "[NtSetValueKey|0|FirewallDisableNotify]"
    $b = "[NtSetValueKey|0|FirewallOverride]"
    $c = "[HttpSendRequest|0|evil.tld]"
  condition:
    2 of them
}
```

(Condition could be weighted too, but the important part is: **tokens came from dynamic report**.)

---



## 6) Train a model and get “useful features” out of it

### 6.0 What the model is *really* doing (CS view)
Each sample is a vector like:

- `x = [count(token_1), count(token_2), ..., count(token_m)]`

and the model learns:

- which tokens are strongly associated with malware
- how to combine token matches into a final decision

There are two models in the paper:
1) **Logistic Regression (LR)** → outputs a **weight per token**
2) **Random Forest (RF)** → outputs **logic paths** (if/else) that can be converted to YARA conditions

---

## 6.1 Logistic Regression (LR) — what it is (in simple but precise terms)

### 6.1.1 The prediction formula
LR is for binary classification (malware vs benign). It computes:

1) a **score** (a linear function):

$$z = \theta^T x = \theta_0 + \sum_{i=1}^{m}\theta_i x_i
$$

2) a **probability** using the sigmoid:
$$P(y=1\mid x;\theta)=\sigma(z)=\frac{1}{1+e^{-z}}
$$

Where:
- `x_i` = the feature value for token i (in our case: count or presence)
- `θ_i` = learned weight for token i
- `θ_0` = bias term (intercept)

### 6.1.2 What training *means* here
Training LR means: choose `θ` so that malware samples tend to get high probability and benign ones low probability.

The paper states they estimate `θ` using **maximum likelihood** (equivalently: minimize log-loss / cross-entropy).

### 6.1.3 What LR gives me as output (the important part)
After training, I get a weight vector:

$$\theta = [\theta_0,\theta_1,\dots,\theta_m]$$
Interpretation (super practical):
- if `θ_i` is **large positive** → token_i is “malware-ish”
- if `θ_i` is **negative** → token_i is “benign-ish” (or anti-signal)
- if `θ_i` ≈ 0 → token_i doesn’t matter much

#### Quick visual intuition
```text
token_i present?  ──► add θ_i to score
token_i absent?   ──► add 0

big +θ_i  => pushes towards malware
big -θ_i  => pushes towards benign
````

---

## 6.2 How LR becomes a YARA rule (this is the key bridge)

### 6.2.1 First: define “strings” = dynamic tokens (NOT PE strings)

I construct YARA `strings:` where each string is literally my dynamic token text, e.g.:

- `[api_name|ret|args...]`
    

Example tokens:

```text
[NtSetValueKey|0|FirewallDisableNotify]
[HttpSendRequest|0|evil.tld]
[NtReadFile|0|C:\Windows\System32\drivers\etc\hosts]
```

So inside YARA:

```yara
strings:
  $s0 = "[NtSetValueKey|0|FirewallDisableNotify]"
  $s1 = "[HttpSendRequest|0|evil.tld]"
  ...
```

### 6.2.2 Second: define match indicators

In the paper’s LR→YARA conversion, each token becomes a binary “matched or not”:

- `match_i = 1` if `s_i` exists in the scanned dynamic-text/CSV
    
- `match_i = 0` otherwise
    

I personally think of it as:

```text
match_i = contains(dynamic_log_text, token_i)
```

### 6.2.3 Third: compute the score in `condition:`

They build a condition that mimics the LR score:

  
$$score = \theta_0 + \sum_{i=1}^{m}\theta_i \cdot match_i  $$


and classify malware if:

```text
score > 0
```

#### Diagram: LR → YARA scoring

```text
(dynamic token scan)
   ┌───────────┐
   │ token i ? │── yes ──► match_i=1 ──► add θ_i
   └───────────┘──  no ──► match_i=0 ──► add 0

final score = θ0 + Σ θ_i * match_i
decision: score > 0  => malware
```

### 6.2.4 Tiny concrete example (so it’s not abstract)

Suppose LR learned:

- `θ0 = -1.0`
    
- `θ_firewall_disable = +2.0`
    
- `θ_evil_domain = +1.5`
    

Then:

- if both tokens are present:
    
    - score = -1.0 + 2.0 + 1.5 = 2.5 → malware
        
- if only one is present:
    
    - score = -1.0 + 2.0 = 1.0 → malware (still)
        
- if none:
    
    - score = -1.0 → benign
        

That’s exactly the kind of logic the paper encodes into YARA conditions.

> Important: the paper’s practical YARA rules can include many tokens (they mention hundreds), but later they _select a smaller top set_ for better tradeoffs.

---

## 7) Random Forest (RF)

### 7.1 What a decision tree does in this context

A decision tree is a set of if/else tests like:

- “is token_17 present?”
    
- “is token_54 count > 0?”
    
- …
    

Each internal node tests a feature; each leaf says “malware” or “benign”.

#### Micro-tree example (conceptual)

```text
                 (token A present?)
                   /         \
                 yes          no
                /              \
      (token B present?)     benign
           /     \
         yes      no
       malware   benign
```

So a single tree outputs:

- malware if it follows a “malicious path”
    
- benign otherwise
    

### 7.2 What a random forest is

A random forest builds **k different trees** (with randomness in feature selection / bootstrapping) and combines them.

Output idea:

- each tree votes
    
- final decision is by **majority vote**
we all know what random forests are just a quick reminder ;)
---

## 7.3 How RF becomes a YARA rule (paper approach)

This is the paper’s main conversion idea:

1. Train the RF (k trees)
    
2. For each tree:
    
    - mark the “malicious” leaves/nodes
        
    - find the **shortest path** from root → a malicious leaf  
        (shortest = fewer conditions = simpler YARA)
        
3. Convert that path into a boolean expression:
    
    - path = (token_5 present) AND (token_99 absent) AND (token_7 present) ...
        
4. Use DFS-style traversal (conceptually) to build an **AST** (logic tree) for YARA
    
5. Combine across trees using **majority vote logic** (their rules combine multiple tree-conditions)
    

### 7.3.1 Diagram: path extraction idea

```text
Tree:
  root
   |
   +--(cond1)--- node
         |
         +--(cond2)--- malicious leaf

=> path condition = cond1 AND cond2
```

### 7.3.2 What RF gives me as output (practically)

RF doesn’t give me a nice weight vector like LR.

Instead it gives me:

- a set of **if/else logic rules**
    
- which naturally translates into YARA boolean conditions
    

That’s why RF-generated rules can be stronger (more expressive) but also heavier (more logic).

---

## 8) Detection step (how the generated YARA is actually used)

### 8.1 What file is YARA scanning?

This is the subtle but crucial point:

- YARA is scanning the **dynamic-feature text/CSV** (the tokenized behavior representation),
    
- not the raw PE’s `.rdata` strings.
    

So the pipeline at detection is:

1. run unknown sample in sandbox
    
2. extract tokens → produce `sample_behavior.txt` (or CSV)
    
3. YARA scans that file and checks which tokens appear
    

### 8.2 What happens during matching?

- each `$s_i` is checked against the dynamic text
    
- then:
    
    - LR-rule computes weighted score and thresholds it
        
    - RF-rule checks whether boolean path conditions are satisfied
        
    - if using multiple rules: flag if any rule triggers (or “top-N rules” strategy)
        

---

## 9) Rule “optimization” in the paper (why they generate many rules)

### 9.1 Why not just train once and dump one giant rule?

Because:

- giant rule can have lots of noisy tokens
    
- false positives increase if you keep everything
    
- detection becomes slower and less robust
    

So their approach is basically:

- generate many candidate rules (from different training splits/groupings)
    
- test them
    
- keep a smaller best-performing subset
    

### 9.2 “Weighted feature” idea (TF-IDF-like intuition)

They also mention a TF-IDF-inspired weighting idea:

- tokens that appear a lot in malware but not in benign become more representative
    
- helps choose better tokens for rules
    

---

## 10) Evaluation setup (what they measure)

They evaluate using standard detection metrics:

- Accuracy
    
- False Positive Rate (FPR)
    
- Precision
    
- Recall
    
- F1-score
    

Dataset setup in the paper (high level):

- large Windows PE set
    
- balanced malware/benign split
    
- train/test split
    

(For my project notes: the exact numbers matter later when I reproduce results; the logic of the pipeline is what I’m focusing on here.)

---

## 11) Experiments they run (what I should learn from them)

### 11.1 Parameters vs no-parameters

They explicitly compare:

- features = API name only  
    vs
    
- features = API name + parameters
    

Result takeaway:

- adding parameters improves detection quality (more context, fewer ambiguous tokens)
    

### 11.2 How many rules to keep (top-N selection)

They rank rules by how often they match malware samples and test:

- top 100, 20, 15, 10, 5 rules
    

Takeaway:

- more rules ≠ always better
    
- around a “sweet spot” (they observe good tradeoffs around ~15 in their setting)
    
- fewer rules can reduce FPR
    

### 11.3 Rule stacking (LR + RF together)

Motivation:

- RF rules can be strong but more complex (slower / heavier logic)
    
- LR rules are simpler (weighted token presence)
    

So they try:

- fixed small RF set + variable number of LR rules
    

Takeaway:

- stacking can improve performance vs using only one family of rules
    

### 11.4 Alternate grouping strategy (precision boost)

They try another grouping where benign is kept as one big set and malware is chunked.  
This tends to:

- push precision up a lot (but may trade off recall/other metrics depending on thresholds)
    

---

## 12) My personal “implementation checklist” (so I don’t get lost)

If I want to implement exactly what the paper is doing (core version):

1. Build tokens: `[api|ret|args...]`
    
2. Per sample: count tokens (dictionary)
    
3. Build X (counts) + Y
    
4. Train LR:
    
    - get θ weights
        
    - generate YARA: strings=tokens, condition=θ0+Σθ_i*match_i > 0
        
5. Train RF:
    
    - extract shortest malicious paths
        
    - generate YARA boolean conditions from those paths
        
6. Generate multiple rules via splitting/grouping
    
7. Rank/select top-N rules + optionally stack LR+RF
    

---
