from catalog import Catalog
from disk_manager import DiskManager
from table_heap import TableHeap
from tuples import decode_row, encode_row

#
class DB:
    def __init__(self, path="data/simple.db"):
        self.dm = DiskManager(path)
        self.cat = Catalog(self.dm)

    def close(self):
        self.dm.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    def create_table(self, name, columns):
        self.cat.create_table(name, columns)

    def list_tables(self):
        return [t.name for t in self.cat.list_tables()]

    def insert(self, name, row):
        info = self._info(name)
        values = self._values_from_dict(info, row)
        data = encode_row(info.col_types, values)
        TableHeap(self.dm, info).insert(data)

    def select(self, name, where=None):
        info = self._info(name)
        self._check_cols(info, where)
        out = []
        for _, _, data in TableHeap(self.dm, info).scan():
            row = dict(zip(info.col_names, decode_row(info.col_types, data)))
            if self._matches(row, where):
                out.append(row)
        return out



    def delete(self, name, where=None):
        info = self._info(name)
        self._check_cols(info, where)
        heap = TableHeap(self.dm, info)
        matched = []
        for pid, slot_id, data in heap.scan():
            row = dict(zip(info.col_names, decode_row(info.col_types, data)))
            if self._matches(row, where):
                matched.append((pid, slot_id))
        for pid, slot_id in matched:
            heap.delete(pid, slot_id)
        return len(matched)

    def update(self, name, set_values, where=None):
        info = self._info(name)
        self._check_cols(info, set_values)
        self._check_cols(info, where)
        heap = TableHeap(self.dm, info)
        matched = []
        for pid, slot_id, data in heap.scan():
            row = dict(zip(info.col_names, decode_row(info.col_types, data)))
            if self._matches(row, where):
                matched.append((pid, slot_id, row))
        for pid, slot_id, row in matched:
            row.update(set_values)
            new_values = [row[c] for c in info.col_names]
            heap.update(pid, slot_id, encode_row(info.col_types, new_values))
        return len(matched)

    def _info(self, name):
        info = self.cat.get_table(name)
        if info is None:
            raise ValueError(f"no table {name}")
        return info
    def _check_cols(self, info, cols):
        if not cols:
            return
        valid = set(info.col_names)
        for c in cols:
            if c not in valid:
                raise ValueError(f"no column {c} in {info.name}")


    def _matches(self, row, where):
        if not where:
            return True
        return all(row[k] == v for k, v in where.items())

    def _values_from_dict(self, info, row):
        self._check_cols(info, row)
        out = []
        for c in info.col_names:
            if c not in row:
                raise ValueError(f"missing column {c}")
            out.append(row[c])
        return out
