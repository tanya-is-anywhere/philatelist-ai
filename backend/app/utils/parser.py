"""Parser for Igor's stamp txt files.

Each .txt file contains stamp data extracted from rusmarka.ru.
Format per file:
    Порядковый номер: <N>
    Ссылка на страницу марки: <URL>
    Цена чистой марки в рублях: <PRICE>
    Координаты углов рамки марки в пикселях (x, y): ...

The filename (without .txt extension) is used as the stamp name.

Returns a dictionary with keys: name, price, url.
"""

from __future__ import annotations

from pathlib import Path


def parse_stamp_file(file_path: Path) -> dict:
    """Parse a single txt file and return a stamp dict.

    Extracts:
    - name: filename without extension
    - price: float from "Цена чистой марки в рублях: <value>"
    - url: from "Ссылка на страницу марки: <URL>"
    """
    name = file_path.stem
    text = file_path.read_text(encoding="utf-8")

    price = 0.0
    url = ""

    for line in text.splitlines():
        line = line.strip()
        if line.startswith("Цена чистой марки в рублях:"):
            # Prices may contain regular, non-breaking and narrow non-breaking
            # spaces as thousands separators (e.g. "1 250,50" or "1\u00a0250,50").
            raw = (
                line.split(":", 1)[1]
                .strip()
                .replace("\u00a0", "")
                .replace("\u202f", "")
                .replace(" ", "")
                .replace(",", ".")
            )
            try:
                price = float(raw)
            except ValueError:
                price = 0.0
        elif line.startswith("Ссылка на страницу марки:"):
            url = line.split(":", 1)[1].strip()

    return {
        "name": name,
        "price": price,
        "url": url,
    }


def parse_directory(directory: Path) -> list[dict]:
    """Parse all .txt files in a directory and return all stamps."""
    all_stamps = []
    txt_files = sorted(directory.glob("*.txt"))
    for txt_file in txt_files:
        all_stamps.append(parse_stamp_file(txt_file))
    return all_stamps


if __name__ == "__main__":
    import sys

    dir_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    for stamp in parse_directory(dir_path):
        print(stamp)