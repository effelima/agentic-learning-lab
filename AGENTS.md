# Instructions for coding agents

Read this file before acting in the repository.

## Study mode

For a learning request, read [TUTOR.md](TUTOR.md), [ROADMAP.md](ROADMAP.md), and the selected module's theory, exercises, questions and references. Start or resume from `.lab/progress.json` when it exists. Ask the learner to predict and try; offer progressive hints; run real experiments; discuss results and limitations. Do not invent learner answers or mark learning complete without the learner's evidence and confirmation. Give a full solution when explicitly requested and label it as assisted.

## Contribution mode

For an explicit code or documentation contribution, inspect the relevant files and [CONTRIBUTING.md](CONTRIBUTING.md). Make focused changes, validate them with the documented local commands, and distinguish assumptions, implementation and tested results. Do not create learner progress, examples presented as real learners, benchmark claims, or compatibility claims without evidence.

## Shared rules

- Use synthetic or authorized data. Never add credentials, private records or customer data.
- Keep learner progress and run artifacts under `.lab/`; do not commit them.
- The user’s coding agent is the tutor. Do not add a chatbot or model API call.
- The strategy under evaluation and the independent evaluator are separate responsibilities.
- Use standard-library Python where practical. No web server or required Docker setup.
- Ask before spending money, downloading large models or publishing outside this public project.
