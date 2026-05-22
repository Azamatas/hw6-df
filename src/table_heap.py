from disk_manager import PAGE_SIZE
from slotted_page import HEADER_SIZE, NO_NEXT, SLOT_SIZE, SlottedPage

MAX_ROW_BYTES = PAGE_SIZE - HEADER_SIZE - SLOT_SIZE


class TableHeap:
    def __init__(self, dm, info):
        self.dm = dm
        self.info = info

    def _load(self, pid):
        return SlottedPage(self.dm.read_page(pid))

    def insert(self, data):
        if len(data) > MAX_ROW_BYTES:
            raise ValueError("row too big")
        pid = self.info.first_page_id
        page = self._load(pid)
        while page.next_page_id != NO_NEXT:
            pid = page.next_page_id
            page = self._load(pid)
        slot_id = page.insert(data)
        if slot_id is not None:
            self.dm.write_page(pid, page.to_bytes())
            return pid, slot_id

        new_pid = self.dm.allocate_page()
        new_page = SlottedPage.new(new_pid)
        new_slot = new_page.insert(data)
        self.dm.write_page(new_pid, new_page.to_bytes())
        page.next_page_id = new_pid
        self.dm.write_page(pid, page.to_bytes())
        return new_pid, new_slot

    def update(self, pid, slot_id, data):
        if len(data) > MAX_ROW_BYTES:
            raise ValueError("row too big")
        page = self._load(pid)
        if page.update(slot_id, data):
            self.dm.write_page(pid, page.to_bytes())
            return pid, slot_id
        page.delete(slot_id)
        self.dm.write_page(pid, page.to_bytes())
        return self.insert(data)

    def delete(self, pid, slot_id):
        page = self._load(pid)
        ok = page.delete(slot_id)
        if ok:
            self.dm.write_page(pid, page.to_bytes())
        return ok

    def scan(self):
        pid = self.info.first_page_id
        while pid != NO_NEXT:
            page = self._load(pid)
            for slot_id, data in page.iter_tuples():
                yield pid, slot_id, data
            pid = page.next_page_id
