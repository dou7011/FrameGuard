from pathlib import Path

BOX_HEADER_BYTES = 8
EXTENDED_HEADER_BYTES = 16
SIZE_IN_EXTENDED_HEADER = 1
SIZE_EXTENDS_TO_END = 0
FRAGMENT_BOX = b"moof"
FRAGMENT_INDEX_BOX = b"mfra"


def _read_top_level_boxes(path: Path) -> set[bytes]:
    file_size = path.stat().st_size
    kinds: set[bytes] = set()
    position = 0
    with path.open("rb") as file:
        while position + BOX_HEADER_BYTES <= file_size:
            file.seek(position)
            header = file.read(EXTENDED_HEADER_BYTES)
            kinds.add(header[4:8])
            size = int.from_bytes(header[:4])
            if size == SIZE_IN_EXTENDED_HEADER:
                size = int.from_bytes(header[8:])
            if size == SIZE_EXTENDS_TO_END or size < BOX_HEADER_BYTES:
                break
            position += size
    return kinds


def is_missing_fragment_index(path: Path) -> bool:
    kinds = _read_top_level_boxes(path)
    return FRAGMENT_BOX in kinds and FRAGMENT_INDEX_BOX not in kinds
