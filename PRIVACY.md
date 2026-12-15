# Privacy

CodeVerity AI accepts public PR URLs or pasted diffs. API review data is scoped to anonymous browser sessions and kept in memory; restarting the process clears it. Do not submit confidential code, credentials or personal data without authorization.

Live provider calls are disabled by default and require operator enablement and user consent. Review provider retention and processing terms before live use. Process-local sessions are not authenticated user accounts. Review logging, retention, authentication and rate limits before production deployment. See [security](SECURITY.md).


## Data from intake to review

| Data path | What it means for the reviewer |
| --- | --- |
| Bundled sample in mock mode | Start here to evaluate behavior without uploading a new real diff to a model provider. |
| Public PR URL | The application fetches public pull request content from GitHub. The changed lines are processed as review input. |
| Pasted diff | The server processes the text you supply. Use a minimized, harmless sample for troubleshooting. |
| Temporary session and queue | Review context is process-local and expires under the configured session behavior. Restarting the process clears it. This is not an authenticated user account or a durable audit log. |
| Opt-in live inference | Review input may be sent to a configured provider only when live mode is enabled and the reviewer consents. Provider retention is a separate matter. |

Before sharing a review result, inspect the copied output for diff text, identifiers or code that does not belong in the intended destination. Do not assume the application's in-memory storage policy applies to external providers, browser copies, proxy logs or issue attachments. Use the [bundled-sample walkthrough](docs/review-workflow.md) for demos, and report suspected exposure through [security reporting](SECURITY.md).
