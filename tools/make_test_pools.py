"""Writes the hand-made VT test pools in pools/open-agriculture/test-*/pool.iop.

Each pool has one data mask that shows one kind of object in many variants, so a
drawing change shows up in a vt-render before/after comparison. Run it from the
repository root: python tools/make_test_pools.py
"""

import pathlib
import struct

ROOT = pathlib.Path(__file__).resolve().parents[1] / "pools" / "open-agriculture"


def u8(value):
    return struct.pack("<B", value)


def u16(value):
    return struct.pack("<H", value)


def i16(value):
    return struct.pack("<h", value)


def u32(value):
    return struct.pack("<I", value)


def i32(value):
    return struct.pack("<i", value)


def f32(value):
    return struct.pack("<f", value)


def pool(children, objects):
    """A working set with one data mask (1000) holding the children."""
    working_set = u16(0) + u8(0) + u8(1) + u8(1) + u16(1000) + u8(0) + u8(0) + u8(0)
    data_mask = u16(1000) + u8(1) + u8(1) + u16(0xFFFF) + u8(len(children)) + u8(0) + b"".join(children)
    return working_set + data_mask + b"".join(objects)


def rectangle_line_suppression():
    """Every line suppression value, with a solid line and with line art."""
    objects = [
        u16(100) + u8(24) + u8(0) + u8(6) + u16(0xFFFF) + u8(0),  # Line attributes: solid, width 6
        u16(101) + u8(24) + u8(0) + u8(6) + u16(0xAAAA) + u8(0),  # Line attributes: line art 1010..., width 6
        u16(200) + u8(25) + u8(2) + u8(8) + u16(0xFFFF) + u8(0),  # Fill attributes: grey
    ]
    children = []
    object_id = 2000
    for row, line in enumerate((100, 101)):
        for suppression in range(16):
            x = 8 + (suppression % 8) * 58
            y = 8 + (suppression // 8) * 58 + row * 130
            objects.append(u16(object_id) + u8(14) + u16(line) + u16(50) + u16(40) + u8(suppression) + u16(200) + u8(0))
            children.append(u16(object_id) + i16(x) + i16(y))
            object_id += 1
    return pool(children, objects)


def output_meter():
    """Meters at the minimum, middle and maximum, with and without border."""
    objects = []
    children = []
    for index, (options, value) in enumerate([(0x07, 50), (0x07, 0), (0x07, 100), (0x05, 30)]):
        object_id = 3000 + index
        objects.append(u16(object_id) + u8(17) + u16(100) + u8(0) + u8(0) + u8(12) + u8(options) + u8(11) + u8(0) + u8(90) +
                       u16(0) + u16(100) + u16(0xFFFF) + u16(value) + u8(0))
        children.append(u16(object_id) + i16(10 + index * 115) + i16(10))
    return pool(children, objects)


def output_number_rounding():
    """Values that float scales get wrong, rounded in the left column and truncated in the right one."""
    cases = [  # value, scale, decimals, options
        (12345678, 0.00001, 5, 0),
        (12345678, 0.00001, 4, 0),
        (10000, 0.01, 2, 0),
        (2675, 0.001, 2, 0),
        (999, 0.001, 2, 0),
        (123456, 1.0, 0, 0),
        (4, 0.001, 2, 4),  # Zero as blank: shown as 0.00, so blank
        (0, 0.01, 2, 4),
    ]
    objects = [u16(100) + u8(23) + u8(0) + u8(4) + u8(0) + u8(0) + u8(0)]  # Font attributes: black 12x16
    children = []
    object_id = 4000
    for row, (value, scale, decimals, options) in enumerate(cases):
        for column, truncate in enumerate((0, 8)):
            objects.append(u16(object_id) + u8(12) + u16(150) + u16(24) + u8(1) + u16(100) + u8(options | truncate) + u16(0xFFFF) +
                           u32(value) + i32(0) + f32(scale) + u8(decimals) + u8(0) + u8(0) + u8(0))
            children.append(u16(object_id) + i16(10 + column * 170) + i16(10 + row * 30))
            object_id += 1
    return pool(children, objects)


def long_input_list():
    """Input Lists with 40 items, longer than the screen: text, pictures with text, no value, and near the bottom.

    Open each one on a VT to check a drop down or list that has to scroll.
    9100 40 text items, value item 25. 9101 the same with no value (255).
    9102 40 items that are a picture and a text. 9103 40 text items, value the last one, near the bottom of the mask.
    """
    def text(object_id, width, height, value):
        return (u16(object_id) + u8(11) + u16(width) + u16(height) + u8(1) + u16(100) + u8(1) + u16(0xFFFF) + u8(0) +
                u16(len(value)) + value.encode("latin-1") + u8(0))

    def square(object_id, colour):
        data = bytes(1 if abs(x - y) < 3 else colour for y in range(24) for x in range(24))
        return u16(object_id) + u8(20) + u16(24) + u16(24) + u16(24) + u8(2) + u8(0) + u8(0) + u32(len(data)) + u8(0) + data

    def input_list(object_id, width, height, value, items):
        return (u16(object_id) + u8(10) + u16(width) + u16(height) + u16(0xFFFF) + u8(value) + u8(len(items)) + u8(1) + u8(0) +
                b"".join(u16(item) for item in items))

    count = 40
    colours = [2, 9, 12, 14, 5, 3, 6, 13]
    objects = [u16(100) + u8(23) + u8(0) + u8(4) + u8(0) + u8(0) + u8(0)]  # Font attributes: black 12x16
    text_items = []
    picture_items = []
    for index in range(count):
        objects.append(text(9200 + index, 220, 28, "Item %d" % (index + 1)))
        text_items.append(9200 + index)
        objects.append(u16(9300 + index) + u8(3) + u16(220) + u16(32) + u8(0) + u8(2) + u8(0) +  # Container: picture and text
                       u16(9400 + index % len(colours)) + i16(4) + i16(4) + u16(9500 + index) + i16(36) + i16(2))
        objects.append(text(9500 + index, 180, 28, "Row %d" % (index + 1)))
        picture_items.append(9300 + index)
    for index, colour in enumerate(colours):
        objects.append(square(9400 + index, colour))
    cases = [  # y, height, value, items, label
        (10, 28, 24, text_items, "Item 25"),
        (60, 28, 255, text_items, "No value"),
        (110, 32, 0, picture_items, "Pictures"),
        (430, 28, count - 1, text_items, "Last item"),
    ]
    children = []
    for index, (y, height, value, items, label) in enumerate(cases):
        object_id = 9100 + index
        objects.append(input_list(object_id, 220, height, value, items))
        objects.append(text(9150 + index, 200, 28, label))
        children.append(u16(9150 + index) + i16(10) + i16(y))
        children.append(u16(object_id) + i16(240) + i16(y))
    return pool(children, objects)


def input_list_encoding():
    """Input Lists with items in every 8-bit font type, in UTF-16, plain pictures and a NULL item.

    Open each one on a VT to check that the drop down shows the items as the field does.
    9100-9105 Latin 1, 9, 2, 4, Cyrillic, Greek. 9106 UTF-16. 9107 pictures. 9108 a NULL item, value item 4.
    """
    def text(object_id, value, font, encoding):
        data = b"\xff\xfe" + value.encode("utf-16-le") if "utf-16" == encoding else value.encode(encoding)  # UTF-16 starts with the byte order mark
        return (u16(object_id) + u8(11) + u16(220) + u16(28) + u8(1) + u16(font) + u8(1) + u16(0xFFFF) + u8(0) +
                u16(len(data)) + data + u8(0))

    def square(object_id, colour):
        data = bytes(1 if abs(x - y) < 3 else colour for y in range(24) for x in range(24))
        return u16(object_id) + u8(20) + u16(24) + u16(24) + u16(24) + u8(2) + u8(0) + u8(0) + u32(len(data)) + u8(0) + data

    fonts = [0, 1, 2, 4, 5, 7]  # Font types, font attributes 100 + index
    objects = [u16(100 + index) + u8(23) + u8(0) + u8(4) + u8(font_type) + u8(0) + u8(0) for index, font_type in enumerate(fonts)]
    cases = [  # label, font, encoding, items
        ("Latin 1", 100, "latin-1", ["Düngerstreuer", "Sämaschine ½", "Pflanzenöl"]),
        ("Latin 9", 101, "iso8859_15", ["Préço € 12", "Œuvre", "Šárka"]),
        ("Latin 2", 102, "iso8859_2", ["Árvíztűrő", "tükörfúrógép", "Łódź"]),
        ("Latin 4", 103, "iso8859_4", ["Ūdens", "Grūdų", "Ķēķis"]),
        ("Cyrillic", 104, "iso8859_5", ["Сеялка", "Опрыскиватель", "Жатка"]),
        ("Greek", 105, "iso8859_7", ["Σπαρτική", "Ψεκαστικό", "Θεριζοαλωνιστική"]),
        ("UTF-16", 100, "utf-16", ["Árvíztűrő", "Сеялка Ψεκ", "播种机 ✓ ✕"]),
    ]
    lists = []  # label, value, items
    item_id = 9200
    for label, font, encoding, values in cases:
        items = []
        for value in values:
            objects.append(text(item_id, value, font, encoding))
            items.append(item_id)
            item_id += 1
        lists.append((label, 1, items))
    pictures = []
    for colour in (2, 9, 12, 14):
        objects.append(square(item_id, colour))
        pictures.append(item_id)
        item_id += 1
    lists.append(("Pictures", 0, pictures))
    objects.append(text(item_id, "After NULL", 100, "latin-1"))
    lists.append(("NULL item", 3, [9200, 0xFFFF, 9201, item_id, 9202]))  # A NULL item gives no row
    children = []
    for index, (label, value, items) in enumerate(lists):
        object_id = 9100 + index
        y = 10 + index * 50
        objects.append(u16(object_id) + u8(10) + u16(220) + u16(28) + u16(0xFFFF) + u8(value) + u8(len(items)) + u8(1) + u8(0) +
                       b"".join(u16(item) for item in items))
        objects.append(text(9150 + index, label, 100, "latin-1"))
        children.append(u16(9150 + index) + i16(10) + i16(y))
        children.append(u16(object_id) + i16(240) + i16(y))
    return pool(children, objects)


def main():
    pools = {
        "test-rectangle-line-suppression": rectangle_line_suppression(),
        "test-output-meter": output_meter(),
        "test-output-number-rounding": output_number_rounding(),
        "test-long-input-list": long_input_list(),
        "test-input-list-encoding": input_list_encoding(),
    }
    for slug, data in pools.items():
        folder = ROOT / slug
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "pool.iop").write_bytes(data)
        print(f"Wrote {folder / 'pool.iop'}")


if __name__ == "__main__":
    main()
