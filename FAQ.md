# Frequently asked questions

**Do I need an API key?** No. Mock mode runs deterministic feedback without provider calls. A GitHub token is optional for authorized public PR fetches.

**Does CodeVerity merge pull requests?** No. It produces advisory recommendations; a human decides whether to merge.

**Does a high similarity score establish plagiarism?** No. Shared templates, boilerplate and similar solutions can produce high scores.

**Where are reviews stored?** Anonymous browser sessions hold review data in process memory. Restarting the backend clears it. This is not a durable multi-user account system.

**Can I use GitHub Pages for the application?** Not for the Python backend. Use a Python-capable host; see [deployment](docs/deployment.md).

**Does the historical evaluation prove production accuracy?** No. Its small labeled set is illustrative.

**Who maintains the current project?** Brajesh Kumar. See [maintainers](MAINTAINERS.md) and [provenance](PROVENANCE.md).
