"""Check this site's generated HTML and both search indexes against Hugo's draft list."""

import csv
import json
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit


def route(url):
    return unquote(urlsplit(url).path).strip("/")


def main():
    output = Path(sys.argv[1])
    if not (output / "index.html").is_file():
        sys.exit("Hugo output is missing its home page")

    indexed = set()
    for path in ("index.json", "search/index.json"):
        index = json.loads((output / path).read_text(encoding="utf-8"))
        indexed.update(route(entry["permalink"]) for entry in index)
    drafts = csv.DictReader(sys.stdin)
    if not drafts.fieldnames or "permalink" not in drafts.fieldnames:
        sys.exit("Expected CSV output from hugo list drafts with a permalink column")

    count = 0
    leaked = []
    for draft in drafts:
        permalink = draft["permalink"]
        if not permalink:
            sys.exit("Hugo reported a draft without a permalink")
        count += 1
        slug = route(permalink)
        target = output / slug
        if (
            slug in indexed
            or target.is_file()
            or (target / "index.html").is_file()
            or (output / f"{slug}.html").is_file()
        ):
            leaked.append(permalink)

    if leaked:
        sys.exit("Draft URLs found in the Hugo output:\n" + "\n".join(leaked))
    print(f"Checked {count} draft URL(s): absent from HTML and both search indexes")


if __name__ == "__main__":
    main()
