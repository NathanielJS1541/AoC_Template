# Contribution Guidelines

This document outlines the contribution guidelines for this repository. Please
ensure you fully read and understand this before contributing. It is especially
important that you follow the [AoC license](#aoc-licensing-terms) and
[repository rules](#repository-rules)!

Finally, see the [getting started](#getting-started) section to structure your
contributor directory.

If you're new to [`git`](https://git-scm.com/) and
[GitHub](https://github.com/), check the
[getting started with git](#getting-started-with-git) section for some
resources.

<!-- omit from toc -->
## Contents

- [AoC Licensing Terms](#aoc-licensing-terms)
- [Getting Started With Git](#getting-started-with-git)
- [Repository Rules](#repository-rules)
- [Getting Started](#getting-started)
- [Leaderboard](#leaderboard)
  - [How It Works](#how-it-works)
  - [The `.github` Directory](#the-github-directory)


## AoC Licensing Terms

The [Advent of Code](https://adventofcode.com/about) explicitly prohibits
redistribution of the puzzle text and inputs. Please **do not** commit them!

## Getting Started With Git

If you're unfamiliar with [`git`](https://git-scm.com/) and
[GitHub](https://github.com/), I'd recommend checking out
[GitHub's getting started documentation](https://docs.github.com/en/get-started/learning-to-code/getting-started-with-git)
to learn how to use both `git` and GitHub.

I'd also recommend [GitHub Desktop](https://desktop.github.com/download/) or
[GitKraken](https://www.gitkraken.com/) as more beginner-friendly `git` clients.

You can also create your own GitHub repositories to practise using Git.

## Repository Rules

I know this is boring, but these are here for a reason!

- Always work in your own branch, and create a
  [Pull Request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request)
  to merge your work into `main` regularly. You can complete this pull request
  yourself, but it makes it much easier for multiple users to contribute to the
  same repository.
- Do not push directly to `main`! See the rule above!
- Do not rebase `main`! This has the potential to create confusing scenarios for
  others, or overwrite others' work if they have based work on a commit that you
  rebase.
- Do not `git push --force`! People can and will lose work this way. Use
  `git push --force-with-lease` instead if you must, and only on **your**
  branches. If you get an error, it means someone else has pushed commits to
  your branch that you haven't fetched and you **shouldn't** continue!
- Make your commit messages well-structured and clear:
  - The commit **subject** is the first line of a commit message, and should be
    a short summary of the change (ideally 50 characters or less!). Some
    examples include: `chore: add root .gitignore for common IDEs` or
    `feat: add solution for day 1 part 1`.
  - The commit **body** is separated from the **subject** by a blank line, and
    can be multiple lines long (ideally each line should be 72 characters or
    less!). This can contain a more detailed description of your change. For
    example, a full commit message might look like this:
    ```
    chore: add root .gitignore for common IDEs

    I've added a "best guess" root `.gitignore` file for the IDEs that
    I think are most commonly used.
    ```

## Getting Started

- Create your own named directory inside this repository to reflect your name;
  for example, [`nat`](./nat/). From there, you can structure it however you
  like, but make sure to create your own `README.md` and link it to the
  [contributors section of the main README.md](./README.md#contributors).
- Use a `.gitignore` file locally within your own directory for
  language-specific ignore rules. `.gitignore` files are applied to the
  directory they are in, and any subdirectories below that. Because there will
  be many additions to the `.gitignore` file for each language people use,
  keeping them within your own directory means they can be customised to the
  languages you are using without creating merge conflicts for other people.
  GitHub maintains a
  [repository of `.gitignore` templates](https://github.com/github/gitignore) if
  you need some inspiration.
- There is a `.gitignore` in the root of the repository, which contains the
  `.gitignore` templates for various common IDEs (Visual Studio, VSCode,
  JetBrains, etc.). If your IDE needs files ignored in the `.gitignore`, they
  should be added here to ensure dotfiles your IDE generates when you open the
  repository are ignored, as these are usually placed in the root directory.

## Leaderboard

The **Score** column of the
[contributors table in the main README.md](./README.md#contributors) is updated
automatically from our Advent of Code private leaderboard. For your score to
appear:

1. Join the private leaderboard on Advent of Code (ask the repository owner for
   the join code).
2. Add a row for yourself to the contributors table, with:
   - Your **GitHub username, including the `@`** (e.g. `@NathanielJS1541`) in
     the **Contributor** column.
   - The **Score** column left empty; it will be filled in for you.
   - A link to your directory or its `README.md` in the **Solutions** column
     (e.g. `[nat/](./nat/README.md)`).
3. Ask the repository owner to link your Advent of Code account to your GitHub
   username. This mapping is stored as a private repository secret.

### How It Works

- Whenever commits are pushed to `main` (for example, when you merge a Pull
  Request), a GitHub Actions workflow fetches the latest leaderboard and updates
  the scores of everyone in the table.
- If any scores changed, the `github-actions[bot]` user commits the updated
  `README.md` to `main`. Remember to `pull` before working on `main` locally!
- Advent of Code asks that the leaderboard isn't requested more than once every
  15 minutes, so if the last update was less than 15 minutes ago, the workflow
  skips the update. Your score will be updated by the next push after that.
- Only the **Score** column of existing rows is changed. The workflow will never
  add, remove, or reorder rows, so adding yourself to the table is up to you.

### The `.github` Directory

The [`.github/`](./.github/) directory contains the leaderboard workflow and
script, which have access to private repository secrets. To keep those secrets
safe:

- Everything in `.github/` is owned by the repository owner, as listed in
  [`.github/CODEOWNERS`](./.github/CODEOWNERS). Pull requests that change
  anything in `.github/` **can't be merged until a code owner approves them**.
  Pull requests that don't touch `.github/` can still be merged by you as
  normal.
- The secrets are only available to workflows running on `main`, so changing
  the workflow on your own branch won't give it access to them.
- If you'd like to suggest a change to the workflow or script, open a pull
  request and ask the repository owner to review it. Try to keep it separate
  from your solutions, so your solutions aren't held up waiting for review!
