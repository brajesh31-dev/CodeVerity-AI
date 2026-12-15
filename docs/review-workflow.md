# Review a bundled sample from intake to mentor triage

Use the bundled sample in **mock mode** for a first walkthrough. It exercises the review interface without using a real pull request, sending repository material to a model provider, or spending an inference quota. The public Pages showcase presents documentation and screenshots; use the full application or a local development instance for the interactive flow.

## Follow a review without treating it as a decision

1. Open the review form and select a bundled sample. Keep live inference off. Choose the track and roadmap week that match the sample context.
2. Run the review and inspect the summary. The system sorts observations by the configured rubric and may flag kinds of defects, possible similarity and testing gaps. Read the affected diff line and surrounding intent before relying on a suggestion.
3. Open the mentor queue in the same browser session. Compare how the new item is presented and whether its priority helps a human decide what to look at first. Session state is temporary and should not be used as a durable review record.
4. Make a human decision. If an observation is unsupported, omit it. If more context is needed, ask about the change, not the author's motives. A label from the tool is not a merge, a misconduct finding, or proof of a security defect.

~~~mermaid
flowchart LR
  A[Choose a bundled sample] --> B[Parse changed lines]
  B --> C[Deterministic or mock review]
  C --> D[Inspect lines and reason about impact]
  D --> E[Sort for human attention]
  E --> F[Human review decision]
~~~

## Interpret the different kinds of output

| Output | Treat it as | What a human should check |
| --- | --- | --- |
| Static observation | A prompt to inspect a specific pattern | The line belongs to the change, the pattern applies in context, and there is a practical impact. |
| Rubric comment | A suggestion about one review dimension | Proposed behavior fits the project conventions and does not solve a different problem. |
| Similarity signal | A request for context, not an authorship verdict | Shared scaffolding, tests, teaching exercises or standard syntax may explain overlap. |
| Triage label | Queue ordering, not merge approval | Tests, repository policy, reviewer responsibility and any unresolved concerns. |

Do not paste customer data, access keys, unapproved private diffs or production logs. To report a failure, use the sample name, visible result, exact revision, mock/live setting, and a minimal harmless description rather than the original patch. For a privacy or confidentiality concern, use [private reporting guidance](../SECURITY.md).

## Check the operating mode before a live integration

Live inference needs explicit operator configuration and user consent. It can send submitted review material to a configured model provider. A public repository URL and consent to run a demo do not automatically authorize sending every part of that change to a provider. If a team adopts live mode, decide the allowed inputs and review [privacy](../PRIVACY.md), [configuration](configuration.md) and applicable provider terms before enabling it. Use mock mode whenever the intended takeaway is interface behavior rather than provider output.
