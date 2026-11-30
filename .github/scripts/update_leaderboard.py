#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only

"""Update the README Contributors table from an Advent of Code private leaderboard.

This script is run by the `.github/workflows/update-leaderboard.yml` workflow,
but is self-contained (standard library only) so that it can also be run and
tested locally.

Overview:
    1. Load the mapping of Advent of Code member IDs to GitHub usernames.
    2. Load the leaderboard JSON, either from the API URL stored in an
       environment variable or from a local file. API requests are rate
       limited to one per 15 minutes using a small "state file" holding the time
       of the last request.
    3. Find the table under the "## Contributors" heading in the README and
       update the Score cell of every existing row whose Contributor cell
       matches a mapped GitHub username. Rows are never added or removed.
    4. Re-render the table with aligned columns and write the README back out
       only if something changed.

Environment variables:
    AOC_LEADERBOARD_URL  Private leaderboard API URL.
    AOC_USER_MAP         JSON object mapping AoC member IDs to GitHub usernames,
                         e.g. {"1234567": "NathanielJS1541"}.

Local testing without hitting the API:
    python .github/scripts/update_leaderboard.py --payload-file payload.json --user-map-file user_map.json

Local testing against the real API (respects the 15 minute limit):
    AOC_LEADERBOARD_URL='https://...' \
        python .github/scripts/update_leaderboard.py --user-map-file user_map.json
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# Advent of Code asks that private leaderboard JSON is not requested more than
# once every 15 minutes.
MIN_FETCH_INTERVAL_S = 15 * 60

# The README heading the table lives under. Must match the line exactly.
SECTION_HEADING = "## Contributors"

# Header cell text (exactly as written in the README) used to locate the
# columns, so the columns can be reordered or new ones added without breaking
# the script.
CONTRIBUTOR_HEADER = "**Contributor**"
SCORE_HEADER = "**Score**"

def parse_args() -> argparse.Namespace:
    """Parse command line arguments. All have defaults suitable for CI.

    Returns:
        argparse.Namespace: Parsed command line arguments.
    """

    # Use the first line of the module docstring as the --help description.
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--readme",
        default="README.md",
        type=Path,
        help="Path to the README containing the Contributors table.",
    )
    parser.add_argument(
        "--state-file",
        default=".aoc-last-fetch",
        type=Path,
        help="File storing the Unix time of the last API request.",
    )
    parser.add_argument(
        "--payload-file",
        type=Path,
        help="Read the leaderboard from this file instead of the API.",
    )
    parser.add_argument(
        "--user-map-file",
        type=Path,
        help="Read the user map from this file instead of AOC_USER_MAP.",
    )
    return parser.parse_args()


def fetch_payload(state_file: Path) -> dict | None:
    """Fetch the leaderboard, or return None if the last fetch was too recent.

    The state file contains a single Unix timestamp of the last request. In CI
    it is persisted between runs using the GitHub Actions cache; locally it is
    just a file in the working directory (ignored by git).

    Args:
        state_file (Path): Path to the file storing the Unix time of the last API request.

    Returns:
        dict | None: The leaderboard payload as a dictionary, or None if the last fetch was too recent.
    """

    # The URL is only ever read from the environment (never a CLI argument) so
    # that it doesn't end up in the workflow logs.
    url = os.environ.get("AOC_LEADERBOARD_URL")
    if not url:
        sys.exit("AOC_LEADERBOARD_URL is not set.")

    # Rate limit guard: bail out early if the last request was too recent. A
    # missing state file (first run, or the cache was evicted) means that the
    # request should proceed.
    if state_file.exists():
        elapsed = time.time() - float(state_file.read_text().strip())
        if elapsed < MIN_FETCH_INTERVAL_S:
            print(f"Last fetch was {elapsed:.0f}s ago (minimum {MIN_FETCH_INTERVAL_S}s); skipping.")
            return None

    # Recorded before the request so failed attempts also count towards the
    # limit.
    state_file.write_text(f"{time.time()}\n")

    # Advent of Code asks automated tools to identify themselves via the
    # User-Agent. GITHUB_REPOSITORY ("owner/repo") is set automatically in CI.
    repo = os.environ.get("GITHUB_REPOSITORY", "local")
    request = urllib.request.Request(
        url,
        headers={"User-Agent": f"github.com/{repo} update_leaderboard.py"},
    )
    # Exception messages are deliberately not echoed, as they may contain the URL.
    # An invalid/expired URL typically redirects to an HTML login page, which
    # surfaces here as a JSONDecodeError.
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        sys.exit(f"Leaderboard request failed with HTTP {e.code}.")
    except urllib.error.URLError:
        sys.exit("Leaderboard request failed (network error).")
    except json.JSONDecodeError:
        sys.exit("Leaderboard response was not valid JSON (check the URL).")


def load_user_map(user_map_file: Path | None) -> dict[str, str]:
    """Load the AoC member ID -> GitHub username mapping.

    The mapping is keyed by AoC member ID rather than display name, because
    display names can be changed, duplicated, or hidden (anonymous users).
    Member IDs can be found in the leaderboard JSON, or on the AoC settings
    page.

    Returned usernames are normalised (no leading "@", lower case) as GitHub
    usernames are case-insensitive.

    Args:
        user_map_file (Path | None): Optional path to a JSON file containing the AoC member ID -> GitHub username mapping.

    Returns:
        dict[str, str]: Mapping from AoC member ID (as a string) to GitHub username (normalised to lower case without leading "@").
    """

    # A file takes priority for local testing, as CI uses the AOC_USER_MAP
    # environment variable.
    raw = (
        user_map_file.read_text()
        if user_map_file
        else os.environ.get("AOC_USER_MAP", "")
    )
    if not raw.strip():
        sys.exit("No user map provided (set AOC_USER_MAP or --user-map-file).")
    # The JSON error isn't echoed, as it can include a snippet of the mapping.
    try:
        user_map = json.loads(raw)
    except json.JSONDecodeError:
        sys.exit("User map is not valid JSON.")
    # Member IDs in the payload are string keys, so normalise ours to match.
    return {str(k): v.lstrip("@").lower() for k, v in user_map.items()}


def split_row(line: str) -> list[str]:
    """Split a Markdown table row like "| a | b |" into ["a", "b"].

    Escaped pipes ("\\|") inside cells are not supported, as the Contributors
    table has no need for them.

    Args:
        line (str): A Markdown table row string, e.g., "| a | b |".

    Returns:
        list[str]: List of cell contents with leading and trailing whitespace removed.
    """
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def extract_contributor_username(cell: str) -> str:
    """Extract and normalise a GitHub username from a Markdown table cell.

    The cell can either contain a plain username or a Markdown link with the
    username as the link text. The returned username is normalised by removing
    any leading "@" and converting it to lower case.

    Args:
        cell (str): The content of the Markdown table cell.

    Returns:
        str: The normalised GitHub username extracted from the cell.
    """
    cell = cell.strip()
    link = re.fullmatch(r"\[([^\]]+)\]\([^)]+\)", cell)
    if link:
        cell = link.group(1).strip()
    return cell.lstrip("@").lower()


def align_cell(text: str, width: int, align: str) -> str:
    """Pad a cell's text to the column width according to its alignment.

    Args:
        text (str): The text content of the cell.
        width (int): The width to pad the cell to.
        align (str): The alignment of the cell ("left", "right", or "center").

    Returns:
        str: The padded cell text according to the specified alignment.
    """
    if align == "right":
        return text.rjust(width)
    if align == "center":
        # Odd padding puts the extra space on the left. This matches common
        # Markdown table formatters, so manual and automated edits agree and
        # don't produce noisy whitespace-only diffs.
        pad = width - len(text)
        return " " * (pad - pad // 2) + text + " " * (pad // 2)
    return text.ljust(width)


def render_table(header: list[str], separator: list[str], body: list[list[str]]) -> list[str]:
    """Render a Markdown table with all columns padded to a consistent width.

    Updating a score can change a column's width, so the whole table is
    re-rendered rather than just the changed cell, keeping it neatly aligned
    in the raw Markdown.

    Args:
        header (list[str]): The header row of the table.
        separator (list[str]): The separator row indicating column alignments.
        body (list[list[str]]): The body rows of the table.

    Returns:
        list[str]: The rendered Markdown table as a list of strings, one per row.
    """

    # Work out each column's alignment from the separator row:
    #   :---:  centre    ---:  right    ---  or  :---  left
    alignments = []
    for cell in separator:
        if cell.startswith(":") and cell.endswith(":"):
            alignments.append("center")
        elif cell.endswith(":"):
            alignments.append("right")
        else:
            alignments.append("left")

    # Each column is as wide as its widest cell. Markdown requires at least 3
    # dashes in the separator, hence the minimum of 3.
    widths = [
        max(3, *(len(row[i]) for row in [header, *body]))
        for i in range(len(header))
    ]

    def render_row(row: list[str]) -> str:
        cells = (align_cell(c, w, a) for c, w, a in zip(row, widths, alignments))
        return "| " + " | ".join(cells) + " |"

    # Separator cells span the full cell width (text width + 1 space either
    # side), with colons replacing the outer dashes to mark alignment.
    sep_cells = []
    for width, align in zip(widths, alignments):
        dashes = "-" * width
        sep_cells.append(
            {
                "center": f":{dashes}:",
                "right": f"-{dashes}:",
                "left": f"-{dashes}-",
            }[align]
        )

    return [
        render_row(header),
        "|" + "|".join(sep_cells) + "|",
        *(render_row(row) for row in body),
    ]


def update_readme(text: str, scores: dict[str, int]) -> tuple[str, int]:
    """Update scores for existing rows. Returns the new text and rows matched.

    `scores` maps normalised GitHub usernames to their leaderboard score.

    Args:
        text (str): The content of the README file.
        scores (dict[str, int]): A mapping of normalised GitHub usernames to their leaderboard score.

    Returns:
        tuple[str, int]: A tuple containing the updated README text and the number of rows matched and updated.
    """

    # Split on "\n" (not splitlines) so joining back preserves the file exactly,
    # including the trailing newline.
    lines = text.split("\n")
    try:
        i = lines.index(SECTION_HEADING) + 1
    except ValueError:
        sys.exit(f"'{SECTION_HEADING}' heading not found in README.")

    # Skip prose/callouts to the first table line, but stop if we reach another
    # heading, so a table from a different section is never edited by mistake.
    while i < len(lines) and not lines[i].startswith("|"):
        if lines[i].startswith("#"):
            sys.exit("No table found in the Contributors section.")
        i += 1
    # The table is every consecutive line starting with "|": lines[i:end].
    end = i
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    # A valid table needs at least a header row and a separator row.
    if end - i < 2:
        sys.exit("No table found in the Contributors section.")

    header, separator, *body = (split_row(line) for line in lines[i:end])
    # Pad short rows with empty cells so every row has one cell per column.
    for row in body:
        row.extend([""] * (len(header) - len(row)))
    try:
        user_col = header.index(CONTRIBUTOR_HEADER)
        score_col = header.index(SCORE_HEADER)
    except ValueError:
        sys.exit(f"Table must have '{CONTRIBUTOR_HEADER}' and '{SCORE_HEADER}' columns.")

    # Only existing rows are updated. Rows for unmapped users (or empty rows
    # left as placeholders) are left untouched.
    matched = 0
    for row in body:
        user = extract_contributor_username(row[user_col])
        if user and user in scores:
            row[score_col] = str(scores[user])
            matched += 1

    lines[i:end] = render_table(header, separator, body)
    return "\n".join(lines), matched


def main() -> None:
    """Main entry point for the script."""

    # Parse command-line arguments.
    args = parse_args()

    # Load the map first so a misconfigured environment variable fails before
    # using up an API request.
    user_map = load_user_map(args.user_map_file)

    # A local payload file bypasses both the API and the rate limit guard.
    if args.payload_file:
        payload = json.loads(args.payload_file.read_text())
    else:
        payload = fetch_payload(args.state_file)
        if payload is None:
            # Rate limited: exit successfully so the workflow doesn't fail.
            return

    # Build {github_username: score} for mapped members only. The payload's
    # "members" object is keyed by AoC member ID, and "local_score" is the
    # score shown on the private leaderboard.
    #
    # Names/IDs are not logged, to avoid leaking the user mapping in public
    # logs.
    scores = {
        user_map[member_id]: member["local_score"]
        for member_id, member in payload["members"].items()
        if member_id in user_map
    }
    print(f"{len(scores)} of {len(payload['members'])} leaderboard members are mapped.")

    text = args.readme.read_text()
    new_text, matched = update_readme(text, scores)
    print(f"{matched} README rows matched.")
    # Only write when changed, so the workflow's "git diff" check sees no
    # changes and doesn't create an empty commit.
    if new_text != text:
        args.readme.write_text(new_text)
        print("README updated.")
    else:
        print("README unchanged.")


# Entry point for the script. This ensures that the main function is called
# when the script is executed directly.
if __name__ == "__main__":
    main()
