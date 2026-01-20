
---

---

### First Sight

At first glance, YARA feels _deceptively simple_: you write a few **string patterns** and a **condition**, and suddenly you can tag files that “look like” a malware family.

In practice, that simplicity is the point YARA lets you express:

- **What to look for** (strings / byte patterns / regex)
    
- **How much evidence is enough** (logic in the `condition`)
    
- **Extra context** (metadata like author, date, references)
    

![Cheat Sheet](https://img.veeam.com/blog/wp-content/uploads/2025/07/24210327/veeam_Yara_Rules_Cheatsheet_one_pager-1.png)

**YARA is a tool aimed at (but not limited to) helping malware researchers identify and classify malware samples.**  
You can think of it as a **rule-based fingerprinting language**: instead of relying on hashes (which change easily), you match on _traits that tend to stay the same_ across variants.

---


#### What YARA is _really_ doing

A YARA rule is basically a **repeatable checklist** for “does this thing look like that malware (or that technique)?” Instead of relying on hashes (which change constantly), YARA matches **stable clues** inside a file or process—like distinctive strings, small byte patterns, or structural traits—then decides “match / no match” using a simple condition. When enough of those clues show up together, you treat it as a strong hint that the sample belongs to a specific family or behavior pattern.

![](https://cymulate.com/uploaded-files/2025/04/Key-Practices-for-Success-blog-infographic-1024x692.png)

#### Why it helps in malware analysis

In real investigations, you rarely want to answer “is this _exactly_ the same file?”—you want “is this **related**?” YARA helps you **label and hunt** at scale: scan a folder of suspicious files, scan a disk image, or even scan memory, and quickly find artifacts that share the same fingerprints. That speeds up triage, clustering variants, and catching “same malware, different wrapper” situations.

#### The “strings-first” mindset (and its limit)

Most people start with strings because it’s fast: you grab a couple of distinctive markers and match them. The catch is that strings can be noisy or easy to change, so the next step is usually adding a little structure—like “require 2–3 markers together” and “only match if it looks like a Windows PE file.” That’s the difference between a rule that catches a malware family and a rule that matches random software.

![](https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhpVpKXLvhY-CcsCcYwK8MO2uIivsKpjj9orfcbFQAQseeqxMc3j_qAh-QqBoHpCnR-k-Q6xrMsrGCFSDpr29xxL6Pf0ck_ZY7Gy4Q6YGKleHs9B8rf6cLxlq4Uwc3UqHwKCBQH5jS_2uwJ/s640/PEFile1.jpg) 


---
### How to write a YARA rule

A YARA rule is a small program that answers: **“Does this file/process contain these indicators in this combination?”**  
Every rule has a **name** and a **condition**. A **strings** section is optional.

```yara
rule my_rule_name
{
  strings:
    $s1 = "hello" ascii
    $s2 = { 90 90 90 }   // hex bytes

  condition:
    $s1 and $s2
}
```

---

### The 2 main sections

**1) `strings:` (optional)**  
Defines what you want to search for. Each string has an id like `$a`, `$my_str_1`.

Types of strings:

- **Text**: `"powershell -enc"` (can add `ascii`, `wide`, `nocase`, `fullword`)
    
- **Hex**: `{ E8 ?? ?? ?? ?? 83 C4 04 }` (good for stable byte patterns)
    
- **Regex**: `/\/api\/v\d+\/(beacon|task)/ nocase`
    

**2) `condition:` (required)**  
Logic that decides if it matches. Common patterns:

- Single string: `$a`
    
- Counts/thresholds: `2 of ($s*)`
    
- Combine logic: `($a or $b) and not $c`
    
- Use file properties: `filesize < 2MB`
    

Example “strings-first” beginner rule:

```yara
rule Demo_Suspicious_PowerShell
{
  strings:
    $a = "powershell" nocase
    $b = "-enc" nocase
  condition:
    all of them
}
```

---

### Naming rules and strings (identifier rules)

- Rule names look like C identifiers: letters/digits/underscore, **not starting with a digit**
    
- Case-sensitive, max length 128
    
- String ids start with `$` then letters/digits/underscore (e.g., `$cfg_1`)
    

---

### Reserved keywords table (can’t be used as identifiers)

|Category|Keywords|
|---|---|
|Logic|`all`, `and`, `any`, `for`, `in`, `none`, `not`, `of`, `or`, `them`|
|Booleans|`true`, `false`, `defined`|
|Sections / Rule|`rule`, `private`, `global`, `meta`, `strings`, `condition`, `import`, `include`|
|String modifiers / ops|`ascii`, `wide`, `nocase`, `fullword`, `xor`, `base64`, `base64wide`, `matches`, `contains`, `startswith`, `endswith`, `iequals`, `icontains`, `istartswith`, `iendswith`|
|File / entry|`filesize`, `entrypoint`|
|Integer readers|`int8`, `int8be`, `int16`, `int16be`, `int32`, `int32be`, `uint8`, `uint8be`, `uint16`, `uint16be`, `uint32`, `uint32be`|
|Offsets|`at`|

---

<div style="display:flex; gap:16px; align-items:flex-start;">

  <div style="flex:1;">
    <h4>Why YARA rules are useful</h4>
    <p>
      Hashes change easily, but malware families often keep repeated traits (strings, byte patterns,
      config markers, structural hints). YARA lets you express those traits as rules and scan
      files/memory to classify, hunt, and cluster related samples—even when the exact file changes.
    </p>
  </div>

  <img src="https://media.tenor.com/Omk8kAs7vbsAAAAj/luigi-think.gif"
       alt="Luigi thinking"
       width="140" />

</div>
