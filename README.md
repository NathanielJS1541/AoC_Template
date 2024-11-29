# Advent of Code Template

A template repository for repos containing solutions to the yearly
[Advent of Code](https://adventofcode.com/) challenges.

This template is designed for repos where multiple people will be tackling the
[Advent of Code](https://adventofcode.com/) challenges at the same time.
However, this can easily be adapted for a single contributor by simply
flattening the "contributor directory" structure shown in the
[getting started](#getting-started) section.

<!-- omit from toc -->
## Contents

- [Getting Started](#getting-started)
- [Contributors](#contributors)
- [License](#license)
  - [What This Means For You](#what-this-means-for-you)
    - [For Contributors](#for-contributors)
    - [For Users](#for-users)

## Getting Started

Anyone contributing to this repo should review the
[`CONTRIBUTING.md`](./CONTRIBUTING.md) document before doing so.

Contributors should also follow the following structure for consistency:

```text
AoC                    # Repository root.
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
> After creating your contributor directory, make sure you add your main
> `README.md` to the [contributors](#contributors) section!

## Contributors

Here you can get links to the `README`s within everyone's directory.

> [!TIP]
> Remove the example contributor directory after consuming this template!

- [Nat](./nat/README.md)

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
