# Advent of Code Template

A template for GitHub repositories containing solutions to the yearly
[Advent of Code](https://adventofcode.com/) challenges.

This template is designed for repositories where multiple people will be
tackling th [Advent of Code](https://adventofcode.com/) challenges at the same
time. However, this can easily be adapted for a single contributor by simply
flattening the "contributor directory" structure shown in the
[getting started](#getting-started) section.

<!-- omit from toc -->
## Contents

- [Getting Started](#getting-started)
- [Template Setup](#template-setup)
  - [Leaderboard Secrets](#leaderboard-secrets)
  - [Protecting the Workflow](#protecting-the-workflow)
  - [Testing Locally](#testing-locally)
- [Contributors](#contributors)
- [License](#license)
  - [What This Means For You](#what-this-means-for-you)
    - [For Contributors](#for-contributors)
    - [For Users](#for-users)

## Getting Started

Anyone contributing to this repository should review the
[`CONTRIBUTING.md`](./CONTRIBUTING.md) document before doing so.

Contributors should also follow the following structure for consistency:

```text
AoC                    # Repository root.
 ├─ .github/           # GitHub Actions workflows: Here be dragons!
 ├─ .gitignore         # Repository root .gitignore file.
 ├─ CONTRIBUTING.md    # Contribution guidelines.
 ├─ LICENSE            # Repository license.
 ├─ README.md          # Main README (You are here!).
 └─ nat/               # Example contributor's directory.
     ├─ README.md      # Example contributor's README.
     ├─ .gitignore     # Example contributor's .gitignore file.
     └─ day01/         # Example directory for contributor's day 1 challenge.
```

> [!TIP]
> After creating your contributor directory, make sure you add yourself to the
> [contributors](#contributors) section!

## Template Setup

> [!NOTE]
> This section is for whoever creates a repository from this template. It can
> be removed once setup is complete.

This template includes a GitHub Actions workflow
([`update-leaderboard.yml`](./.github/workflows/update-leaderboard.yml)) that
keeps the **Score** column of the [contributors](#contributors) table up to
date with a private Advent of Code
[leaderboard](https://adventofcode.com/leaderboard/private). Each time commits
are pushed to `main`, it runs
[`update_leaderboard.py`](./.github/scripts/update_leaderboard.py), which:

1. Fetches the leaderboard JSON, at most once every 15 minutes (as requested by
   Advent of Code).
2. Updates the score of each **existing** row in the table whose contributor
   matches a leaderboard member. Rows are never added or removed.
3. Commits the updated `README.md` back to `main`.

### Leaderboard Secrets

The leaderboard URL and the mapping of Advent of Code users to GitHub users are
kept private using
[environment secrets](https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/managing-environments-for-deployment).
An environment is used rather than plain repository secrets because anyone with
write access can push a modified workflow to their own branch, and repository
secrets would be available to it. Environment secrets can be restricted to
`main`.

1. In your repository, go to **Settings** -> **Environments** -> **New
   environment** and name it `leaderboard` (this must match `environment:` in
   the workflow).
2. Under **Deployment branches and tags**, select **Selected branches and
   tags**, and add a rule for `main`.
3. Under **Environment secrets**, add:

| **Secret**               | **Value**                                                          |
|:-------------------------|:-------------------------------------------------------------------|
| `AOC_LEADERBOARD_URL`    | The private leaderboard's JSON URL, including `?view_key=…`.       |
| `AOC_USER_MAP`           | JSON mapping AoC member IDs to GitHub usernames (see below).       |
| `LEADERBOARD_DEPLOY_KEY` | Optional. See [protecting the workflow](#protecting-the-workflow). |

> [!WARNING]
> Don't also add these as repository secrets
> (**Settings** -> **Secrets and variables** -> **Actions**), as those are
> available to workflows on every branch.

To get the leaderboard URL, open your private leaderboard on Advent of Code and
follow the link to its JSON API. Make sure it is the read-only link containing a
`view_key`, so the workflow doesn't need your session cookie.

`AOC_USER_MAP` is keyed by Advent of Code **member ID** (the keys of the
`members` object in the leaderboard JSON), because display names can change or
be anonymous. GitHub usernames are case-insensitive and the `@` is optional:

```json
{
  "1234567": "NathanielJS1541",
  "8912345": "@another-github-user"
}
```

Remember to update `AOC_USER_MAP` whenever someone new joins.

You may also need to:

- Check that **Settings** -> **Actions** -> **General** -> **Workflow
  permissions** doesn't prevent the workflow requesting write access.
- Uncomment the `schedule` trigger in the workflow if you want scores to update
  without anyone pushing.

You can run the workflow manually from the **Actions** tab to check it works.

### Protecting the Workflow

The environment stops other branches reading the secrets, but someone with
write access could still change the workflow or script on `main` itself. To
prevent this without having to review every pull request, changes to
`.github/` can be made to require your approval, while all other pull requests
can still be merged by their authors.

1. Edit [`.github/CODEOWNERS`](./.github/CODEOWNERS) and replace
   `@NathanielJS1541` with your GitHub username (or a team). Code owners must
   have write access to the repository.
2. Go to **Settings** -> **Rulesets** -> **Rulesets** -> **New ruleset** ->
   **New branch ruleset**, and configure:
   - **Enforcement status**: Active.
   - **Target branches**: Add target -> **Include default branch**.
   - **Restrict deletions** and **Block force pushes**: enabled.
   - **Require a pull request before merging**: enabled, with **Required
     approvals** set to `0` and **Require review from Code Owners** enabled.
     Pull requests that don't touch `.github/` can then be merged without
     review.
   - **Bypass list**: add **Repository admin** so you can still push directly.
3. Give contributors the **Write** role (**Settings** -> **Collaborators**).
   The **Maintain** and **Admin** roles can change rulesets and secrets.

> [!NOTE]
> Classic branch protection rules require at least one approval before code
> owner review can be enabled, which would mean reviewing every pull request.
> Use a ruleset instead.

Requiring pull requests on `main` also blocks the workflow's own push using the
default `GITHUB_TOKEN`. To allow it, use a deploy key that bypasses the
ruleset:

1. Generate a key pair locally with no passphrase, e.g.
   `ssh-keygen -t ed25519 -N "" -C "leaderboard" -f leaderboard_key`.
2. Go to **Settings** -> **Deploy keys** -> **Add deploy key**, paste the
   contents of `leaderboard_key.pub`, and tick **Allow write access**.
3. Add the contents of `leaderboard_key` (the private key) as the
   `LEADERBOARD_DEPLOY_KEY` secret in the `leaderboard` environment.
4. In the ruleset's **Bypass list**, add **Deploy keys**.
5. Delete both key files locally.

The workflow's commits include `[skip ci]` in the commit body, so its own pushes
don't trigger another run.

### Testing Locally

The script only uses the Python standard library (3.10+). To test it without
accessing the API, save a copy of the leaderboard JSON as `payload.json`, and
your user map as `user_map.json` (this is ignored by git so the mapping isn't
committed by accident), then run from the repository root:

```sh
python3 .github/scripts/update_leaderboard.py --payload-file payload.json --user-map-file user_map.json
```

To test against the real API, omit `--payload-file` and set the
`AOC_LEADERBOARD_URL` environment variable instead. The time of the request is
stored in `.aoc-last-fetch` (also ignored by git), and further requests are
skipped for 15 minutes. Run with `--help` for all options.

## Contributors

Here you can get links to the `README`s within everyone's directory.

> [!TIP]
> Remove the example contributor and directory after consuming this template!

|                     **Contributor**                    | **Score** |      **Solutions**      |
|:------------------------------------------------------:|:---------:|:-----------------------:|
| [@NathanielJS1541](https://github.com/NathanielJS1541) |           | [nat/](./nat/README.md) |

## License

By contributing to this repository, you agree that all contributions are
licensed under the
[GNU Affero General Public License v3.0](https://www.gnu.org/licenses/agpl-3.0.txt).
Please review the [LICENSE](./LICENSE) for the full terms and license text.

```
SPDX-License-Identifier: AGPL-3.0-only
```

### What This Means For You

#### For Contributors

- Your code will remain open source and must be shared under the same `AGPL-3.0`
  license.
- Any changes or additions you make must also be licensed under `AGPL-3.0`.

#### For Users

- `AGPL-3.0-only` is a **copyleft** license; you are free to use, modify, and
  share this code, but any derivative work or modified version must also be
  licensed under `AGPL-3.0`.
- If you deploy any of the code publicly, you must make the source code
  available to users. This includes versions of the code that are accessible to
  users over a network (including web services and any network-accessible
  deployment).
- The software is provided “as is”, without any express or implied warranty.
  See the [LICENSE](./LICENSE) file for details.
