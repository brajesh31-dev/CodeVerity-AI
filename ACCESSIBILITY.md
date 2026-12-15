# Accessibility review for CodeVerity AI

The GitHub Pages showcase is a static project site. The interactive React application and its mentor queue require a configured FastAPI service. Evaluate the interfaces separately. Use a bundled sample in mock mode for the interactive checks; no private diff, credentials, or live inference is needed.

## Review real tasks

| Task | What to try | What should remain perceivable |
| --- | --- | --- |
| Find the interactive app from the showcase | Use Tab and Enter to open the descriptive application link | Clear link purpose and visible focus before navigation |
| Choose review input | Reach the input choices, sample selector and submit button without a pointer | Labels, current choice and which fields are required |
| Recover from invalid input | Submit without the required input, then correct it | A readable error that identifies the affected field instead of relying on a red outline |
| Read a review | Use the bundled sample and navigate the result and changed lines | Heading structure, review labels and conclusions that do not depend on color alone |
| Inspect a long diff line | Try a narrow viewport and 200% browser zoom, then scroll the diff where needed | Surrounding controls remain on screen or reachable without horizontal page scrolling |
| Switch to the mentor queue | Navigate away from the review and find the newest result in the same session | Readable priority labels and a sensible focus path, without depending on animation |

## Record evidence

Test a narrow and a wide viewport. Use keyboard only first, then check accessible names and headings with a screen reader if you support that browser and assistive-technology combination. Review visible focus, contrast in rendered states, and announcements for progress or validation. Repeat with motion reduction enabled; transitions should not be necessary to identify the final result.

These are acceptance criteria, not a statement of accessibility conformance. Automated browser checks cannot verify all screen-reader, zoom, or keyboard behavior. If a task is blocked, record the page, browser, zoom, exact revision, interaction path, and expected versus observed state. Share only bundled-sample details. See [the mock review walkthrough](docs/review-workflow.md), [testing](docs/testing.md), and [support](SUPPORT.md).
