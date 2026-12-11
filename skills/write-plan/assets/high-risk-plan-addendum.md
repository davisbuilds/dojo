## Optional Execution Risk Prompts

Use only the concerns relevant to the work, in prose, a diagram, a table, or an
existing reference. These prompts are not required headings or task fields.

- What authority and ambient credentials does each effect use?
- Where can execution stop between effects, and how will recovery or
  reconciliation establish a safe state?
- What must agree across producers, readers, retries, duplicates, legacy state,
  and cleanup? What makes a partial rollout safe?
- Which evidence is consumed later, who produces it, and what protects its
  identity, capture, and freshness?
- Which unproven assumption needs a runtime probe before a dependent action?
- What would show that the proposed proof missed the outcome or passed on an
  empty/trivial case?
- Which review findings remain blocking, and what evidence closes them?
