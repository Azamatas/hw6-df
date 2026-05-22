import struct

from slotted_page import SLOT_SIZE, SlottedPage
from tuples import CODE_TO_TYPE, TYPE_CODES

CATALOG_PAGE_ID = 0


class TableInfo:
    def __init__(self, name, first_page_id, columns):
        self.name = name
        self.first_page_id = first_page_id
        self.columns = columns

    @property
    def col_names(self):
        return [c[0] for c in self.columns]

    @property
    def col_types(self):
        return [c[1] for c in self.columns]


class Catalog:
    def __init__(self, dm):
        self.dm = dm
        if dm.num_pages == 0:
            dm.allocate_page()
            page = SlottedPage.new(CATALOG_PAGE_ID)
            dm.write_page(CATALOG_PAGE_ID, page.to_bytes())

    def _load(self):
        return SlottedPage(self.dm.read_page(CATALOG_PAGE_ID))

    def get_table(self, name):
        page = self._load()
        for _, data in page.iter_tuples():
            info = _decode(data)
            if info.name == name:
                return info
        return None

    def list_tables(self):
        page = self._load()
        return [_decode(d) for _, d in page.iter_tuples()]

    def create_table(self, name, columns):
        if not name:
            raise ValueError("empty table name")
        if not columns:
            raise ValueError("no columns")
        if self.get_table(name) is not None:
            raise ValueError(f"table {name} already exists")
        seen = set()
        for cname, ctype in columns:
            if cname in seen:
                raise ValueError(f"duplicate column {cname}")
            seen.add(cname)
            if ctype not in TYPE_CODES:
                raise ValueError(f"unknown type {ctype}")

        tup = _encode(TableInfo(name, 0, columns))
        cat = self._load()
        if len(tup) + SLOT_SIZE > cat.free_space():
            raise RuntimeError("catalog page is full")

        first_page_id = self.dm.allocate_page()
        first_page = SlottedPage.new(first_page_id)
        self.dm.write_page(first_page_id, first_page.to_bytes())

        info = TableInfo(name, first_page_id, columns)
        cat = self._load()
        cat.insert(_encode(info))
        self.dm.write_page(CATALOG_PAGE_ID, cat.to_bytes())
        return info


def _encode(info):
    parts = []
    nb = info.name.encode("utf-8")
    parts.append(struct.pack("<H", len(nb)))
    parts.append(nb)
    parts.append(struct.pack("<I", info.first_page_id))
    parts.append(struct.pack("<H", len(info.columns)))
    for cname, ctype in info.columns:
        cnb = cname.encode("utf-8")
        parts.append(struct.pack("<H", len(cnb)))
        parts.append(cnb)
        parts.append(struct.pack("<B", TYPE_CODES[ctype]))
    return b"".join(parts)


def _decode(data):
    i = 0
    (nl,) = struct.unpack_from("<H", data, i)
    i += 2
    name = data[i:i + nl].decode("utf-8")
    i += nl
    (fp,) = struct.unpack_from("<I", data, i)
    i += 4
    (nc,) = struct.unpack_from("<H", data, i)
    i += 2
    cols = []
    for _ in range(nc):
        (cnl,) = struct.unpack_from("<H", data, i)
        i += 2
        cname = data[i:i + cnl].decode("utf-8")
        i += cnl
        cols.append((cname, CODE_TO_TYPE[data[i]]))
        i += 1
    return TableInfo(name, fp, cols)
