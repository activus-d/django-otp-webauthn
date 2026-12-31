# Trial of the documentation agents

This fork of [django-otp-webauthn](https://github.com/Stormbase/django-otp-webauthn) tests a workflow that keeps the documentation up to date. When someone merges code into the `docs-trial` branch, three AI agents decide whether the documentation needs to change. If it does, a bot opens a pull request for a person to review.

[Damilola Oladele](https://damilola-oladele.dev/) runs the trial, which has sent nothing to the original project. For the software itself, read [the project's README](../README.md).

## What to look at

These pull requests show the workflow with three code changes:

| Code change | Documentation by the agents |
| --- | --- |
| [New setting that limits passkeys per user](https://github.com/activus-d/django-otp-webauthn/pull/12) | [Pull request 13](https://github.com/activus-d/django-otp-webauthn/pull/13) |
| [404 response when no related origins are set](https://github.com/activus-d/django-otp-webauthn/pull/15) | [Pull request 16](https://github.com/activus-d/django-otp-webauthn/pull/16) |
| [Renamed argument of a template tag](https://github.com/activus-d/django-otp-webauthn/pull/17) | [Pull request 18](https://github.com/activus-d/django-otp-webauthn/pull/18) |

When the agents decide that a change needs no documentation, the bot lists the reason in [the decisions issue](https://github.com/activus-d/django-otp-webauthn/issues/10). Pull requests 1 to 9 come from earlier experiments with a different setup.

## How to ask the agents for changes

You need write access to this fork. Open a pull request from the bot, add your comments, and submit the review with *Request changes*. The agents add a commit and answer each comment. For a small request, post a comment that starts with `/docs` and says what you want.

Each pull request can have three rounds. After that, a person finishes the work.

## Branches that the trial uses

The following table explains the branches that belong to the trial:

| Branch | Purpose |
| --- | --- |
| `docs-trial` | The branch that the workflow watches. It is the default branch during the trial |
| `main` | The project's code without the trial |
| `docs-agent/<RUN_ID>` | The agents' work for one pull request |
| `docs-agent-audit` | Fingerprints that show whether a record was changed. Don't edit this branch |

Each merge of code into `docs-trial` starts a paid run, so please ask Damilola before you merge code there.

## Where to find the rest

The workflow uses two private repositories, which need an invitation:

- [docs-agent](https://github.com/activus-d/docs-agent): The agents, the program that runs them, and [the guide](https://github.com/activus-d/docs-agent/blob/guide/README.md).
- [docs-agent-records](https://github.com/activus-d/docs-agent-records): The record of every step that the agents took.
