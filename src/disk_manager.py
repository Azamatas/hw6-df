import os

PAGE_SIZE = 4096


class DiskManager:
    # open or create a database
    def __init__(self, path):
        if not os.path.exists(path):
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            open(path, "wb").close()
        size = os.path.getsize(path)
        if size % PAGE_SIZE != 0:
            raise ValueError("file size is not a multiple of page size")
        self.f = open(path, "r+b")
        self.num_pages = size // PAGE_SIZE

    def read_page(self, page_id):
        self.f.seek(page_id * PAGE_SIZE)
        data = self.f.read(PAGE_SIZE)
        if len(data) != PAGE_SIZE:
            raise IOError("short read")
        return data

    def write_page(self, page_id, data):
        if len(data) != PAGE_SIZE:
            raise ValueError("data must be one page")
        self.f.seek(page_id * PAGE_SIZE)
        self.f.write(data)
        self.f.flush()
        if page_id == self.num_pages:
            self.num_pages += 1

    # append a page 0
    def allocate_page(self):
        pid = self.num_pages
        self.write_page(pid, b"\x00" * PAGE_SIZE)
        return pid

    def close(self):
        if not self.f.closed:
            self.f.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
