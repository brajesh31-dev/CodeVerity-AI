# CodeVerity AI

![CodeVerity AI — intelligent code review and quality assurance](assets/branding/banner.svg)

**Analyze · Detect · Review · Prioritize**

CodeVerity AI is a proposed adaptation of an AI-assisted pull-request review and mentor-triage application. The adaptation workspace is maintained by Brajesh Kumar ([brajesh31-dev](https://github.com/brajesh31-dev), formerly brajesh31). [Portfolio](https://brajesh31.com/).

> Publication status: preparation in progress. This repository currently contains independently prepared branding and documentation only. The original application archive has no supplied license, and redistribution authorization has not been established. The application is not deployed. See [provenance](PROVENANCE.md).

## Contents

- [Project overview](#project-overview)
- [Proposed workflow](#proposed-workflow)
- [Technology stack](#technology-stack)
- [Verification status](#verification-status)
- [Documentation](#documentation)
- [Publication and licensing](#publication-and-licensing)

## Project overview

The locally prepared application is designed to support first-pass code review, structured feedback, possible code-similarity detection, and mentor prioritization. Automated findings are advisory; they do not replace human review or establish plagiarism.

## Proposed workflow

~~~mermaid
flowchart LR
  A[Public PR or pasted diff] --> B[Parse and validate]
  B --> C[Static checks and similarity]
  C --> D[Mock or explicitly authorized live review]
  D --> E[Structured feedback and triage]
  E --> F[Human reviewer]
~~~

The diagram describes the local adaptation, not a service operating from this repository.

## Technology stack

| Layer | Local adaptation |
| --- | --- |
| Interface | React, TypeScript, Vite and Tailwind |
| API | FastAPI and Pydantic |
| Alternative demo | Streamlit |
| Similarity | Scikit-learn |
| Testing | pytest |
| Hosting candidate | Containerized Python application |

## Verification status

The local preparation reported 56 passing Python tests, including 12 new regression cases. Frontend dependency installation and browser testing remain incomplete. No public CI or deployment result is claimed here.

## Documentation

| Guide | Purpose |
| --- | --- |
| [Documentation index](docs/README.md) | Navigation |
| [Provenance](PROVENANCE.md) | Rights and attribution status |
| [Security](SECURITY.md) | Intended disclosure and deployment safeguards |
| [Roadmap](ROADMAP.md) | Remaining engineering and publication work |
| [Contributing](CONTRIBUTING.md) | Contribution process |
| [Accessibility](ACCESSIBILITY.md) | Interface and documentation review |
| [Support](SUPPORT.md) | Reporting and feedback |
| [Code of conduct](CODE_OF_CONDUCT.md) | Community expectations |
| [Privacy](PRIVACY.md) | Data-handling boundaries |
| [Disclaimer](DISCLAIMER.md) | Review and evaluation limitations |
| [Maintainers](MAINTAINERS.md) | Adaptation maintenance identity |
| [Changelog](CHANGELOG.md) | Repository changes |
| [Testing](docs/testing.md) | Verification plan |
| [Deployment](docs/deployment.md) | Release and hosting requirements |

## Publication and licensing

The original archive supplied no project license. Its original authorship and third-party rights are not transferred by rebranding. An application-wide MIT license, original source import and public application deployment are pending rights clearance. No ownership claim is made for the original application.
