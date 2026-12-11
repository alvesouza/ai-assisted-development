"""L05 Question 2 (PP section 14 Challenge): one address book stored as fixed binary records and as XML,
then a version 2 that adds a variable-length `directions` field. Shows what breaks for old readers.
Run: python address_book.py  (stdlib only)."""
import struct
import xml.etree.ElementTree as ET

PEOPLE = [{"name": "Ada Lovelace", "phone": "+44 20 7946 0001"},
          {"name": "Alan Turing", "phone": "+44 20 7946 0002"}]
V1 = struct.Struct("<32s16s")                      # fixed record: name, phone (UTF-8, NUL padded)


def bin_write_v1(people):
    return b"".join(V1.pack(p["name"].encode(), p["phone"].encode()) for p in people)


def bin_read_v1(data):
    out = []
    for off in range(0, len(data) - V1.size + 1, V1.size):
        name, phone = V1.unpack_from(data, off)
        out.append({"name": name.rstrip(b"\0").decode(errors="replace"),
                    "phone": phone.rstrip(b"\0").decode(errors="replace")})
    return out


def bin_write_v2(people):
    """v2: v1 record followed by a 2-byte length and the UTF-8 directions (variable length)."""
    out = b""
    for p in people:
        d = p.get("directions", "").encode()
        out += V1.pack(p["name"].encode(), p["phone"].encode()) + struct.pack("<H", len(d)) + d
    return out


def xml_write(people):
    root = ET.Element("addressbook", version="2" if any("directions" in p for p in people) else "1")
    for p in people:
        e = ET.SubElement(root, "person")
        for k, v in p.items():
            ET.SubElement(e, k).text = v
    return ET.tostring(root, encoding="unicode")


def xml_read_v1(text):
    """A reader written for v1: it looks up the fields it knows and ignores the rest."""
    return [{"name": e.findtext("name"), "phone": e.findtext("phone")} for e in ET.fromstring(text).iter("person")]


if __name__ == "__main__":
    assert bin_read_v1(bin_write_v1(PEOPLE)) == PEOPLE
    assert xml_read_v1(xml_write(PEOPLE)) == PEOPLE
    v2 = [dict(PEOPLE[0], directions="Second door on the left, past the Analytical Engine."), dict(PEOPLE[1])]
    old_on_new_bin = bin_read_v1(bin_write_v2(v2))
    print("v1 binary reader on v2 data:", old_on_new_bin)
    assert old_on_new_bin != PEOPLE                  # misaligned records: silent garbage, no error
    assert xml_read_v1(xml_write(v2)) == PEOPLE      # old XML reader still correct on new data
    print("binary sizes v1/v2:", len(bin_write_v1(PEOPLE)), len(bin_write_v2(v2)),
          "| XML v2 chars:", len(xml_write(v2)))
    print("address_book: all assertions passed")
