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

from pathlib import Path
from typing import List, Dict


def parse_stamp_file(file_path: Path) -> Dict[str, str]:
    """Parse a single txt file and return a stamp dict.

    Extracts fields from file content:
    - name: filename without extension (default, can be overridden by content)
    - price: from "Цена чистой марки в рублях: <value>"
    - url: from "Ссылка на страницу марки: <URL>"

    Returns a dictionary with keys: name, price, url.
    """
    # Use filename without extension as the name
    name = file_path.stem

    text = file_path.read_text(encoding="utf-8")
    price = ""
    url = ""

    for line in text.splitlines():
        line = line.strip()
        if line.startswith("Цена чистой марки в рублях:"):
            price = line.split(":", 1)[1].strip()
        elif line.startswith("Ссылка на страницу марки:"):
            url = line.split(":", 1)[1].strip()

    # Default price if not found
    if not price:
        price = "0"

    return {
        "name": name,
        "price": price,
        "url": url,
    }


def parse_directory(directory: Path) -> List[Dict[str, str]]:
    """Parse all .txt files in a directory and return all stamps."""
    all_stamps = []
    txt_files = sorted(directory.glob("*.txt"))
    for txt_file in txt_files:
        stamp = parse_stamp_file(txt_file)
        all_stamps.append(stamp)
    return all_stamps


if __name__ == "__main__":
    import sys
    from pathlib import Path

    dir_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    stamps = parse_directory(dir_path)
    for s in stamps:
        print(s)