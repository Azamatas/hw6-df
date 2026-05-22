import struct

from disk_manager import PAGE_SIZE

HEADER_SIZE = 12
SLOT_SIZE = 4
NO_NEXT = 0xFFFFFFFF


class SlottedPage:
    # wrap a byte array
    def __init__(self, buf):
        self.buf = bytearray(buf)

    # build an empty page
    @classmethod
    def new(cls, page_id):
        buf = bytearray(PAGE_SIZE)
        struct.pack_into("<IIHH", buf, 0, page_id, NO_NEXT, 0, PAGE_SIZE)
        return cls(buf)

    @property
    def page_id(self):
        return struct.unpack_from("<I", self.buf, 0)[0]

    @property
    def next_page_id(self):
        return struct.unpack_from("<I", self.buf, 4)[0]

    @next_page_id.setter
    def next_page_id(self, v):
        struct.pack_into("<I", self.buf, 4, v)

    @property
    def num_slots(self):
        return struct.unpack_from("<H", self.buf, 8)[0]

    @property
    def free_end(self):
        return struct.unpack_from("<H", self.buf, 10)[0]

    def free_space(self):
        return self.free_end - HEADER_SIZE - self.num_slots * SLOT_SIZE

    def _slot(self, i):
        return struct.unpack_from("<HH", self.buf, HEADER_SIZE + i * SLOT_SIZE)

    def _set_slot(self, i, off, ln):
        struct.pack_into("<HH", self.buf, HEADER_SIZE + i * SLOT_SIZE, off, ln)

    def insert(self, data):
        if len(data) + SLOT_SIZE > self.free_space():
            return None
        new_end = self.free_end - len(data)
        self.buf[new_end:new_end + len(data)] = data
        slot_id = self.num_slots
        self._set_slot(slot_id, new_end, len(data))
        struct.pack_into("<HH", self.buf, 8, slot_id + 1, new_end)
        return slot_id

    def get(self, slot_id):
        if slot_id < 0 or slot_id >= self.num_slots:
            return None
        off, ln = self._slot(slot_id)
        if ln == 0:
            return None
        return bytes(self.buf[off:off + ln])

    def update(self, slot_id, data):
        off, ln = self._slot(slot_id)
        if ln == 0:
            return False
        if len(data) <= ln:
            self.buf[off:off + len(data)] = data
            self._set_slot(slot_id, off, len(data))
            return True
        if len(data) > self.free_space():
            return False
        new_end = self.free_end - len(data)
        self.buf[new_end:new_end + len(data)] = data
        self._set_slot(slot_id, new_end, len(data))
        struct.pack_into("<H", self.buf, 10, new_end)
        return True

    def delete(self, slot_id):
        if slot_id < 0 or slot_id >= self.num_slots:
            return False
        off, ln = self._slot(slot_id)
        if ln == 0:
            return False
        self._set_slot(slot_id, off, 0)
        return True

    def iter_tuples(self):
        for i in range(self.num_slots):
            data = self.get(i)
            if data is not None:
                yield i, data

    def to_bytes(self):
        return bytes(self.buf)
