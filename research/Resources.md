



<div style="display:flex; gap:16px; align-items:flex-start;">

  <div style="flex:1;">
    A small collection of links that help with YARA rule writing, Python integration, and malware analysis workflow.
  </div>

  <img src="https://cdna.artstation.com/p/assets/images/images/054/900/606/original/stella-callahan-callahanstella-fa22-idleloop.gif?1665625940"
       alt="pixel art idle loop"
       width="170" />

</div>

---

## Papers / Research
- YARA + LLMs paper (your pick): https://arxiv.org/html/2504.17198v1

## Official YARA Docs (start here)
- YARA “in a nutshell” (great intro): https://virustotal.github.io/yara/
- Writing rules (language reference): https://yara.readthedocs.io/en/latest/writingrules.html
- Using YARA from Python (yara-python): https://yara.readthedocs.io/en/stable/yarapython.html
- yara-python on PyPI: https://pypi.org/project/yara-python/

## Public Rule Collections (study real rules)
- Neo23x0 / signature-base (huge YARA repo): https://github.com/Neo23x0/signature-base
- Malpedia signator rules (auto-generated code-based rules): https://github.com/malpedia/signator-rules

## Scanning / Hunting Platforms
- YARAify (scan & search using large public rulesets): https://yaraify.abuse.ch/
- VirusTotal Livehunt docs (run your YARA continuously on new files): https://docs.virustotal.com/docs/livehunt

## Handy Malware Analysis Tools (pairs well with YARA)
- FLOSS (deobfuscate strings → better YARA strings): https://github.com/mandiant/flare-floss
- capa (capability detection / clustering): https://github.com/mandiant/capa
- Ghidra (RE suite): https://ghidra.net/
- Detect It Easy (file type/packer ID): https://github.com/horsicq/Detect-It-Easy
- LIEF (parse/modify PE/ELF/Mach-O in code): https://github.com/lief-project/LIEF
- pefile (Python PE parsing): https://github.com/erocarrera/pefile
