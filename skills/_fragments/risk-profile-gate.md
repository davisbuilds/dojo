## Risk Profile

For a new artifact, record `risk_profile: routine|high` and
`readiness: draft|ready` separately from delivery `status`.

- `routine` is the default.
- `high` applies when authority, sensitive data, irreversible effects, migration,
  or agreement across retries and partial failures makes a plausible mistake
  consequential. Judge the actual boundary and consequence, not a keyword or
  the number of files.

Legacy artifacts without these fields remain routine/draft. Reclassify when
source or runtime evidence changes the risk. For high-risk work, consult the
relevant parts of this skill's risk reference; its addendum is optional. The
classification selects review concerns, not a mandatory document layout.
