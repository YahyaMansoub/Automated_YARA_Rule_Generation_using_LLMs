# LLM Notes

# Understanding the big picture

### Should we feed `profile.json` directly?
> No — not raw and not always. We will a *processed, compact* representation of `profile.json` to the LLM (top-ranked features only). Raw full profiles can be large and contain noisy fields; instead select and format the most discriminative fields into a concise prompt or a small JSON payload.

## Do I need to fine tune the externally imported LLm to fit this task ?
> We can start first with doing prompt engineering + few-shot examples to see how well the base LLM performs on generating YARA rules. The key is to first establish a strong baseline with prompt engineering before investing in fine-tuning. If the base LLM can generate reasonably good rules with well-crafted prompts and examples, we may not need fine-tuning at all. However, if we find that the LLM consistently struggles to understand the task or produce high-quality rules, then we can consider fine-tuning to improve performance.
### What does it mean prompt engineering in this context?
> Prompt engineering in this context means carefully designing the input prompts we give to the LLM to maximize its ability to generate accurate and relevant YARA rules. This involves:
- **Structuring the prompt**: Organizing the information we provide in a clear and logical way.
- **Providing examples**: Including a few high-quality examples of YARA rules along with their corresponding features to help the LLM understand the expected output format and content.
- **Iterating and refining**: Testing different prompt formulations and iteratively refining them based on the quality of the generated rules, looking for patterns in what works and what doesn't to further optimize the prompts.
### What about few-shots examples? What does it mean in this context?
> Few-shot examples in this context means providing the LLM (inside the prompt) with a small number of example inputs and their corresponding outputs to help it learn the task.

## The pipeline we will be following :

User uploads/provides profile.json → backend preprocesses it → builds prompt (few‑shot + compact profile) → calls LLM → validates & filters the returned YARA rule → returns the validated rule to user