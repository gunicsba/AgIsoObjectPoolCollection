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


def output_string(object_id, width, height, text, font=100):
    """A transparent Output String with the text."""
    return (u16(object_id) + u8(11) + u16(width) + u16(height) + u8(1) + u16(font) + u8(1) + u16(0xFFFF) + u8(0) +
            u16(len(text)) + text.encode("latin-1") + u8(0))


def focus_frame():
    """Input fields that look like plain text, as old pools draw them, a Button and a soft key.

    Render it with vt-render --focus <id> to see the focus frame on one of them:
    4001 Input Number, 4002 Input String, 4003 Input List, 4004 Input Boolean, 4005 Button, 5001 Key.
    """
    objects = [
        u16(100) + u8(23) + u8(0) + u8(4) + u8(0) + u8(0) + u8(0),  # Font attributes: black 12x16
        u16(4001) + u8(9) + u16(180) + u16(24) + u8(1) + u16(100) + u8(1) + u16(0xFFFF) + u32(1250) + u32(0) +
        u32(100000) + i32(0) + f32(0.01) + u8(2) + u8(0) + u8(0) + u8(1) + u8(0),
        u16(4002) + u8(8) + u16(180) + u16(24) + u8(1) + u16(100) + u16(0xFFFF) + u8(1) + u16(0xFFFF) + u8(0) +
        u8(10) + b"Field 12  " + u8(1) + u8(0),
        u16(4003) + u8(10) + u16(180) + u16(24) + u16(0xFFFF) + u8(0) + u8(2) + u8(1) + u8(0) + u16(4101) + u16(4102),
        output_string(4101, 180, 24, "Select one"),
        output_string(4102, 180, 24, "Seeder"),
        u16(4004) + u8(7) + u8(1) + u16(24) + u16(100) + u16(0xFFFF) + u8(1) + u8(1) + u8(0),
        u16(4005) + u8(6) + u16(120) + u16(40) + u8(7) + u8(0) + u8(1) + u8(0) + u8(1) + u8(0) + u16(4105) + i16(10) + i16(8),
        output_string(4105, 100, 24, "Start"),
        u16(2000) + u8(4) + u8(7) + u8(1) + u8(0) + u16(5001),  # Soft Key Mask with one Key
        u16(5001) + u8(5) + u8(7) + u8(2) + u8(1) + u8(0) + u16(5101) + i16(4) + i16(18),
        output_string(5101, 52, 24, "Next"),
    ]
    labels = ["Number", "String", "List", "Boolean"]
    children = []
    for row, label in enumerate(labels):
        objects.append(output_string(4201 + row, 120, 24, label + ":"))
        children.append(u16(4201 + row) + i16(20) + i16(30 + row * 50))
        children.append(u16(4001 + row) + i16(160) + i16(30 + row * 50))
    children.append(u16(4005) + i16(160) + i16(240))
    working_set = u16(0) + u8(0) + u8(1) + u8(1) + u16(1000) + u8(0) + u8(0) + u8(0)
    data_mask = u16(1000) + u8(1) + u8(1) + u16(2000) + u8(len(children)) + u8(0) + b"".join(children)
    return working_set + data_mask + b"".join(objects)


def string_wrap_strike_through():
    """Crossed out strings, with and without Auto Wrap, in several justifications, next to a plain wrapped one."""
    three_lines = "This auto wrapped string is crossed out and runs over three lines"
    five_lines = "This bottom justified string wraps to five lines, but its object is only three lines high, so two lines are clipped"
    cases = [  # x, y, width, height, font, options, justification, text
        (10, 10, 220, 20, 100, 0, 0, "Crossed out, one line"),
        (250, 10, 220, 20, 100, 0, 1, "Crossed out, middle"),
        (10, 40, 220, 60, 100, 2, 0, three_lines),
        (250, 40, 220, 60, 102, 2, 0, three_lines),  # Plain, for comparison
        (10, 110, 220, 60, 100, 2, 5, three_lines),  # Middle, middle
        (250, 110, 220, 60, 100, 2, 10, three_lines),  # Right, bottom
        (10, 180, 220, 60, 100, 0, 0, "First line\r\nSecond line\r\nThird line"),
        (250, 180, 220, 36, 100, 2, 8, five_lines),  # Left, bottom
        (10, 250, 220, 60, 101, 2, 0, three_lines),  # Crossed out and underlined
    ]
    objects = [
        u16(100) + u8(23) + u8(0) + u8(2) + u8(0) + u8(0x02) + u8(0),  # Font attributes: black 8x12, crossed out
        u16(101) + u8(23) + u8(0) + u8(2) + u8(0) + u8(0x06) + u8(0),  # Font attributes: black 8x12, crossed out, underlined
        u16(102) + u8(23) + u8(0) + u8(2) + u8(0) + u8(0) + u8(0),  # Font attributes: black 8x12
    ]
    children = []
    for index, (x, y, width, height, font, options, justification, text) in enumerate(cases):
        object_id = 6000 + index
        objects.append(u16(object_id) + u8(11) + u16(width) + u16(height) + u8(7) + u16(font) + u8(options) + u16(0xFFFF) +
                       u8(justification) + u16(len(text)) + text.encode("latin-1") + u8(0))
        children.append(u16(object_id) + i16(x) + i16(y))
    return pool(children, objects)


def label(object_id, width, height, text, font=100, background=1, options=1, justification=0):
    """An Output String, transparent unless the options say otherwise."""
    return (u16(object_id) + u8(11) + u16(width) + u16(height) + u8(background) + u16(font) + u8(options) + u16(0xFFFF) +
            u8(justification) + u16(len(text)) + text.encode("latin-1") + u8(0))


def button_border():
    """Buttons with every border option, latched and released, and borders in the face or mask colour."""
    cases = [  # background, border, options, font, text
        (7, 0, 0x00, 100, "Silver, black"),
        (7, 7, 0x00, 100, "Border = face"),
        (1, 1, 0x00, 100, "White on white"),
        (15, 15, 0x00, 101, "Navy, navy"),
        (7, 0, 0x03, 100, "Latched"),
        (15, 15, 0x03, 101, "Navy latched"),
        (7, 0, 0x01, 100, "Latchable, off"),
        (7, 0, 0x20, 100, "No border"),
        (7, 0, 0x04, 100, "Suppress border"),
        (7, 0, 0x10, 100, "Disabled"),
        (7, 0, 0x08, 100, "Transparent"),
    ]
    objects = [
        u16(100) + u8(23) + u8(0) + u8(2) + u8(0) + u8(0) + u8(0),  # Font attributes: black 8x12
        u16(101) + u8(23) + u8(1) + u8(2) + u8(0) + u8(0) + u8(0),  # Font attributes: white 8x12
    ]
    children = []
    for index, (background, border, options, font, text) in enumerate(cases):
        object_id = 7000 + index
        objects.append(u16(object_id) + u8(6) + u16(140) + u16(50) + u8(background) + u8(border) + u8(index + 1) + u8(options) +
                       u8(1) + u8(0) + u16(object_id + 100) + i16(10) + i16(19))
        objects.append(label(object_id + 100, 120, 12, text, font))
        children.append(u16(object_id) + i16(10 + (index % 3) * 155) + i16(10 + (index // 3) * 65))
    objects.append(u16(7020) + u8(6) + u16(24) + u16(24) + u8(7) + u8(0) + u8(20) + u8(0) + u8(0) + u8(0))  # Small, no label
    children.append(u16(7020) + i16(330) + i16(220))
    return pool(children, objects)


def picture(object_id, size, colour=2):
    """A square picture with a white diagonal, 8-bit colour, green unless the colour says otherwise."""
    data = bytes(1 if abs(x - y) < 3 else colour for y in range(size) for x in range(size))
    return (u16(object_id) + u8(20) + u16(size) + u16(size) + u16(size) + u8(2) + u8(0) + u8(0) + u32(len(data)) + u8(0) + data)


def input_list_marker():
    """Input Lists with text, dark and picture items, enabled and disabled, and too small for the arrows."""
    cases = [  # width, height, options, items, text
        (180, 24, 1, [8000, 8001], "Text, enabled"),
        (180, 24, 0, [8000, 8001], "Text, disabled"),
        (180, 24, 1, [8002], "Black item, enabled"),
        (48, 32, 1, [8003], "Picture 48x32"),
        (24, 24, 1, [8004], "Picture 24x24"),
        (20, 24, 1, [8005], "20 px wide"),
        (180, 10, 1, [8006], "10 px high"),
        (180, 24, 1, [8007], "Right justified"),
        (180, 24, 1, [], "No items"),
        (180, 60, 1, [8000], "60 px high"),
    ]
    objects = [
        u16(100) + u8(23) + u8(0) + u8(2) + u8(0) + u8(0) + u8(0),  # Font attributes: black 8x12
        u16(101) + u8(23) + u8(1) + u8(2) + u8(0) + u8(0) + u8(0),  # Font attributes: white 8x12
        label(8000, 180, 24, "Seeder"),
        label(8001, 180, 24, "Sprayer"),
        label(8002, 180, 24, "Black background", 101, background=0, options=0),
        u16(8003) + u8(3) + u16(48) + u16(32) + u8(0) + u8(1) + u8(0) + u16(8013) + i16(12) + i16(4),  # Container with the picture
        picture(8004, 24),
        label(8005, 20, 24, "AB"),
        label(8006, 180, 10, "Ten"),
        label(8007, 180, 24, "Right justified text", justification=2),
        picture(8013, 24),
    ]
    children = []
    for index, (width, height, options, items, text) in enumerate(cases):
        object_id = 8100 + index
        y = 10 + index * 40
        objects.append(u16(object_id) + u8(10) + u16(width) + u16(height) + u16(0xFFFF) + u8(0) + u8(len(items)) + u8(options) +
                       u8(0) + b"".join(u16(item) for item in items))
        objects.append(label(object_id + 100, 200, 12, text))
        children.append(u16(object_id + 100) + i16(10) + i16(y + 6))
        children.append(u16(object_id) + i16(220) + i16(y))
    return pool(children, objects)


def encoded_label(object_id, width, height, text, font, encoding):
    """A transparent Output String in the encoding, UTF-16 with the byte order mark the standard asks for."""
    value = b"\xff\xfe" + text.encode("utf-16-le") if "utf-16" == encoding else text.encode(encoding)
    return u16(object_id) + u8(11) + u16(width) + u16(height) + u8(1) + u16(font) + u8(1) + u16(0xFFFF) + u8(0) + u16(len(value)) + value + u8(0)


def input_list_content():
    """Input Lists whose items use every font type, UTF-16 and pictures, to check the open drop down shows them as the field does."""
    fonts = [(100, 0), (101, 1), (102, 2), (103, 4), (104, 5), (105, 7)]  # ID, font type
    objects = [u16(font) + u8(23) + u8(0) + u8(3) + u8(font_type) + u8(0) + u8(0) for font, font_type in fonts]  # Black 12x16
    texts = {  # font, encoding, items
        "Latin 1": (100, "latin-1", ["Düngerstreuer", "Sämaschine ½", "Pflanzenöl"]),
        "Latin 9": (101, "iso8859_15", ["Préço € 12", "Œuvre", "Šárka"]),
        "Latin 2": (102, "iso8859_2", ["Árvíztűrő", "tükörfúrógép", "Łódź"]),
        "Latin 4": (103, "iso8859_4", ["Ūdens", "Grūdų", "Ķēķis"]),
        "Cyrillic": (104, "iso8859_5", ["Сеялка", "Опрыскиватель", "Жатка"]),
        "Greek": (105, "iso8859_7", ["Σπαρτική", "Ψεκαστικό", "Θεριζοαλωνιστική"]),
        "UTF-16": (100, "utf-16", ["Árvíztűrő", "Сеялка Ψεκ", "播种机 ✓ ✕"]),
    }
    lists = []  # label, value, items
    item_id = 9000
    for name, (font, encoding, items) in texts.items():
        ids = []
        for text in items:
            objects.append(encoded_label(item_id, 220, 28, text, font, encoding))
            ids.append(item_id)
            item_id += 1
        lists.append((name, 1, ids))
    pictures = []
    for colour in (2, 9, 12, 14):  # Green, red, blue, olive
        objects.append(picture(item_id, 24, colour))
        pictures.append(item_id)
        item_id += 1
    lists.append(("Pictures", 0, pictures))
    rows = []
    for index, text in enumerate(("Seeder", "Sprayer", "Mower")):
        objects.append(u16(item_id) + u8(3) + u16(220) + u16(28) + u8(0) + u8(2) + u8(0) +
                       u16(pictures[index]) + i16(2) + i16(2) + u16(item_id + 1) + i16(34) + i16(0))
        objects.append(encoded_label(item_id + 1, 180, 28, text, 100, "latin-1"))
        rows.append(item_id)
        item_id += 2
    lists.append(("Picture + text", 255, rows))
    long_items = []
    for index in range(20):
        if index % 2:
            objects.append(encoded_label(item_id, 220, 28, f"Row {index + 1:2} ő ű", 102, "iso8859_2"))
        else:
            objects.append(encoded_label(item_id, 220, 28, f"Row {index + 1:2} ő ű Ж", 100, "utf-16"))
        long_items.append(0xFFFF if 3 == index else item_id)  # A NULL item gives no row
        item_id += 1
    lists.append(("20, value 12", 12, long_items))
    children = []
    for index, (name, value, items) in enumerate(lists):
        object_id = 9500 + index
        y = 10 + index * 46
        objects.append(u16(object_id) + u8(10) + u16(220) + u16(28) + u16(0xFFFF) + u8(value) + u8(len(items)) + u8(1) +
                       u8(0) + b"".join(u16(item) for item in items))
        objects.append(label(object_id + 100, 200, 16, name))
        children.append(u16(object_id + 100) + i16(10) + i16(y + 8))
        children.append(u16(object_id) + i16(220) + i16(y))
    return pool(children, objects)


def main():
    pools = {
        "test-rectangle-line-suppression": rectangle_line_suppression(),
        "test-output-meter": output_meter(),
        "test-output-number-rounding": output_number_rounding(),
        "test-focus-frame": focus_frame(),
        "test-string-wrap-strike-through": string_wrap_strike_through(),
        "test-button-border": button_border(),
        "test-input-list-marker": input_list_marker(),
        "test-input-list-content": input_list_content(),
    }
    for slug, data in pools.items():
        folder = ROOT / slug
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "pool.iop").write_bytes(data)
        print(f"Wrote {folder / 'pool.iop'}")


if __name__ == "__main__":
    main()
