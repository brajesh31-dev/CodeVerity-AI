# Security policy

CodeVerity AI is in preparation; this repository does not currently operate a review service. Report potential vulnerabilities privately to the repository maintainer. Avoid sharing private diffs, credentials, personal data or exploit payloads in public issues.

## Release requirements

- Verify session isolation, reset scope, request size limits and cross-origin write protections.
- Keep live model inference off by default; require explicit consent and operator authorization.
- Never commit credentials or confidential submissions.
- Validate frontend dependencies, browser behavior and deployment configuration.
- Do not represent anonymous session isolation as full user authentication.
- Keep automated recommendations advisory, with a human responsible for merge decisions.

Production use requires an independent security review and appropriate authentication, data retention and operational controls.
