import struct

TYPES = ("INT", "TEXT", "BOOL")
TYPE_CODES = {"INT": 1, "TEXT": 2, "BOOL": 3}
CODE_TO_TYPE = {v: k for k, v in TYPE_CODES.items()}

INT_MIN = -(2 ** 31)
INT_MAX = 2 ** 31 - 1
TEXT_MAX = 0xFFFF


def encode_row(types, values):
    if len(types) != len(values):
        raise ValueError("wrong number of values")
    out = bytearray()
    for t, v in zip(types, values):
        if t == "INT":
            if not (INT_MIN <= v <= INT_MAX):
                raise ValueError("int out of range")
            out += struct.pack("<i", v)
        elif t == "BOOL":
            out += b"\x01" if v else b"\x00"
        elif t == "TEXT":
            b = v.encode("utf-8")
            if len(b) > TEXT_MAX:
                raise ValueError("text too long")
            out += struct.pack("<H", len(b))
            out += b
        else:
            raise ValueError(f"unknown type {t}")
    return bytes(out)


def decode_row(types, data):
    out = []
    i = 0
    for t in types:
        if t == "INT":
            out.append(struct.unpack_from("<i", data, i)[0])
            i += 4
        elif t == "BOOL":
            out.append(bool(data[i]))
            i += 1
        elif t == "TEXT":
            (ln,) = struct.unpack_from("<H", data, i)
            i += 2
            out.append(data[i:i + ln].decode("utf-8"))
            i += ln
        else:
            raise ValueError(f"unknown type {t}")
    return out
