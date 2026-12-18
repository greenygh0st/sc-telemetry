"""Extract the sc.game.telemetry.v1 protobuf descriptors embedded in StarCitizen.exe.

The game links the generated C++ code, which keeps each .proto file as a
serialized FileDescriptorProto. We locate them by file name, walk the wire
format to find where each one ends, then write .proto source and a
descriptor set.

Usage: python tools/extract_protos.py [path/to/StarCitizen.exe]
"""

import _venv  # noqa: F401  (switches to .venv's Python)

import sys
from pathlib import Path

from google.protobuf import descriptor_pb2

DEFAULT_EXE = Path.home() / (
    "Games/star-citizen/drive_c/Program Files/Roberts Space Industries/"
    "StarCitizen/PTU/Bin64/StarCitizen.exe"
)
FILES = ["sc/game/telemetry/v1/types.proto", "sc/game/telemetry/v1/api.proto"]
OUT = Path(__file__).resolve().parent.parent / "proto"

# FileDescriptorProto field number -> wire type
FDP_FIELDS = {1: 2, 2: 2, 3: 2, 4: 2, 5: 2, 6: 2, 7: 2, 8: 2, 9: 2, 10: 0, 11: 0, 12: 2, 14: 0}


def read_varint(buf, i):
    result = shift = 0
    while True:
        b = buf[i]
        i += 1
        result |= (b & 0x7F) << shift
        if not b & 0x80:
            return result, i
        shift += 7
        if shift > 63:
            raise ValueError("varint too long")


def encode_varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def descriptor_end(buf, start):
    """Walk FileDescriptorProto fields from start; return offset after the last valid one."""
    i = start
    while i < len(buf):
        try:
            tag, j = read_varint(buf, i)
        except (ValueError, IndexError):
            break
        field, wire = tag >> 3, tag & 7
        if FDP_FIELDS.get(field) != wire:
            break
        if wire == 0:
            _, j = read_varint(buf, j)
        else:
            length, j = read_varint(buf, j)
            j += length
        if j > len(buf):
            break
        i = j
    return i


def find_descriptor(buf, name):
    needle = b"\x0a" + encode_varint(len(name)) + name.encode()
    pos = buf.find(needle)
    while pos != -1:
        end = descriptor_end(buf, pos)
        fdp = descriptor_pb2.FileDescriptorProto()
        try:
            fdp.ParseFromString(bytes(buf[pos:end]))
            if fdp.name == name and (fdp.message_type or fdp.service or fdp.enum_type):
                return fdp
        except Exception:
            pass
        pos = buf.find(needle, pos + 1)
    raise SystemExit(f"descriptor for {name} not found")


# --- .proto rendering -------------------------------------------------------

LABELS = {1: "optional", 2: "required", 3: "repeated"}
SCALARS = {
    1: "double", 2: "float", 3: "int64", 4: "uint64", 5: "int32", 6: "fixed64",
    7: "fixed32", 8: "bool", 9: "string", 12: "bytes", 13: "uint32",
    15: "sfixed32", 16: "sfixed64", 17: "sint32", 18: "sint64",
}


def type_name(f, package):
    if f.type in SCALARS:
        return SCALARS[f.type]
    name = f.type_name.lstrip(".")
    prefix = package + "."
    return name[len(prefix):] if name.startswith(prefix) else "." + name


def render_enum(e, ind):
    lines = [f"{ind}enum {e.name} {{"]
    lines += [f"{ind}  {v.name} = {v.number};" for v in e.value]
    lines.append(f"{ind}}}")
    return lines


def render_field(f, package, ind, map_entries):
    tname = type_name(f, package)
    if f.type_name in map_entries:
        k, v = map_entries[f.type_name]
        return f"{ind}map<{type_name(k, package)}, {type_name(v, package)}> {f.name} = {f.number};"
    label = ""
    if f.label == 3:
        label = "repeated "
    elif f.proto3_optional:
        label = "optional "
    return f"{ind}{label}{tname} {f.name} = {f.number};"


def render_message(m, package, ind, scope):
    full = f"{scope}.{m.name}"
    map_entries = {
        f"{full}.{n.name}": (n.field[0], n.field[1])
        for n in m.nested_type if n.options.map_entry
    }
    lines = [f"{ind}message {m.name} {{"]
    if m.reserved_range:
        ranges = [
            str(r.start) if r.end == r.start + 1 else f"{r.start} to {r.end - 1}"
            for r in m.reserved_range
        ]
        lines.append(f"{ind}  reserved {', '.join(ranges)};")
    if m.reserved_name:
        lines.append(f"{ind}  reserved {', '.join(repr(n) for n in m.reserved_name)};")
    for e in m.enum_type:
        lines += render_enum(e, ind + "  ")
    for n in m.nested_type:
        if not n.options.map_entry:
            lines += render_message(n, package, ind + "  ", full)
    # real oneofs exclude the synthetic ones proto3 makes for `optional`
    real_oneofs = {
        f.oneof_index for f in m.field
        if f.HasField("oneof_index") and not f.proto3_optional
    }
    emitted = set()
    for f in m.field:
        if f.HasField("oneof_index") and f.oneof_index in real_oneofs:
            idx = f.oneof_index
            if idx in emitted:
                continue
            emitted.add(idx)
            lines.append(f"{ind}  oneof {m.oneof_decl[idx].name} {{")
            for g in m.field:
                if g.HasField("oneof_index") and g.oneof_index == idx:
                    lines.append(render_field(g, package, ind + "    ", map_entries))
            lines.append(f"{ind}  }}")
        else:
            lines.append(render_field(f, package, ind + "  ", map_entries))
    lines.append(f"{ind}}}")
    return lines


def render_file(fdp):
    pkg = fdp.package
    lines = [f'syntax = "{fdp.syntax or "proto2"}";', "", f"package {pkg};", ""]
    lines += [f'import "{d}";' for d in fdp.dependency]
    if fdp.dependency:
        lines.append("")
    for e in fdp.enum_type:
        lines += render_enum(e, "") + [""]
    for m in fdp.message_type:
        lines += render_message(m, pkg, "", "." + pkg) + [""]
    for s in fdp.service:
        lines.append(f"service {s.name} {{")
        for meth in s.method:
            cs = "stream " if meth.client_streaming else ""
            ss = "stream " if meth.server_streaming else ""
            lines.append(
                f"  rpc {meth.name}({cs}{type_name_str(meth.input_type, pkg)}) "
                f"returns ({ss}{type_name_str(meth.output_type, pkg)});"
            )
        lines += ["}", ""]
    return "\n".join(lines)


def type_name_str(name, package):
    name = name.lstrip(".")
    return name[len(package) + 1:] if name.startswith(package + ".") else "." + name


def main():
    exe = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_EXE
    buf = exe.read_bytes()
    fds = descriptor_pb2.FileDescriptorSet()
    for name in FILES:
        fdp = find_descriptor(buf, name)
        fdp.ClearField("source_code_info")
        fds.file.append(fdp)
        path = OUT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_file(fdp))
        print(f"{name}: {len(fdp.message_type)} messages, {len(fdp.enum_type)} enums, "
              f"{len(fdp.service)} services -> {path.relative_to(OUT.parent)}")
    (OUT / "telemetry.desc").write_bytes(fds.SerializeToString())
    print(f"descriptor set -> proto/telemetry.desc")


if __name__ == "__main__":
    main()
