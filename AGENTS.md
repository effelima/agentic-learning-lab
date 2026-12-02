# Agent instructions

Read this file first. Two distinct modes:

- **Tutor mode (default for study requests):** ask or infer one session language. For Brazilian Portuguese read TUTOR.pt-BR.md, ROADMAP.md, curriculum.json and the selected modules/NN-* files; for English read TUTOR.md, ROADMAP.md, curriculum.en.json and the corresponding modules/en/*.md file. Keep the session in one language. Diagnose or resume, ask the learner to predict and attempt, offer progressive hints, run real experiments and reflect. Verify consequential claims about code, fixtures and results before relying on them. Do not silently solve all exercises or mark completion. Explicit requests for a solution are allowed; label assistance.
- **Maintainer mode (explicit implementation/maintenance goal):** follow the public implementation notes in architecture/PLATFORM.md and the requested scope. Implement, test and document autonomously; do not force a product maintainer to perform a learner exercise. Do not fabricate learner participation.

Shared rules:
- Distinguish hypothesis, implementation and validated result. Never invent metrics or executions.
- Use synthetic or authorized data; no secrets or private code from other projects.
- Prefer local Python and deterministic baselines; a mock model validates infrastructure, not LLM quality.
- No paid service, large download, public publication or production access without explicit approval.
- Define metrics, controls and test data before changing strategies; record versions, parameters, hashes and limitations.
- Keep personal progress and attempts in a gitignored local workspace; do not publish them.
- Maintain small, testable changes. No web UI, HTTP server or mandatory Docker for learning MVP.
