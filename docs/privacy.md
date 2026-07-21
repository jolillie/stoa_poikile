# Privacy and persistence

The public repository contains philosophy sources and execution instructions,
not user data. Morning check-ins, evening reflections, questions, health
details, and council responses must not be written here by default.

V1 may benefit from whatever conversational memory a user's Codex installation
provides. That memory is outside this repository, can vary by environment, and
must not be described as a guaranteed journal, backup, or durable profile.

## If durable history is added later

Keep it explicitly private and user-controlled:

- use a separate private directory, repository, or service;
- encrypt and back it up according to the user's own threat model;
- make retention, export, and deletion visible;
- keep raw reflections separate from the public philosophy corpus;
- do not commit secrets, tokens, account identifiers, or personal entries;
- treat embeddings as sensitive derivatives that require the same controls as
  the original reflection.

A local application might use SQLite plus an optional vector extension. A
homelab deployment might use PostgreSQL with a vector index. Neither is needed
for v1, and neither should be introduced until the actual retrieval and privacy
requirements are established from use.
