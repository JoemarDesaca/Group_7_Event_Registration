from __future__ import annotations

import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "Submission_Package.zip"
TEMP = ROOT / "Submission_Package.repacked.zip"


def raw_local_record(source, info: zipfile.ZipInfo) -> bytes:
    if info.flag_bits & 0x08:
        raise ValueError(f"Data descriptor not supported for {info.filename}")
    source.seek(info.header_offset)
    header = source.read(30)
    if len(header) != 30 or struct.unpack_from("<I", header)[0] != 0x04034B50:
        raise ValueError(f"Invalid local header for {info.filename}")
    name_size, extra_size = struct.unpack_from("<HH", header, 26)
    variable = source.read(name_size + extra_size)
    payload = source.read(info.compress_size)
    if len(payload) != info.compress_size:
        raise ValueError(f"Truncated payload for {info.filename}")
    return header + variable + payload


def central_record(info: zipfile.ZipInfo) -> bytes:
    name = info.filename.encode("utf-8" if info.flag_bits & 0x800 else "cp437")
    extra = info.extra
    comment = info.comment
    year, month, day, hour, minute, second = info.date_time
    dos_time = (hour << 11) | (minute << 5) | (second // 2)
    dos_date = ((year - 1980) << 9) | (month << 5) | day
    made_by = (info.create_system << 8) | info.create_version
    fields = struct.pack(
        "<IHHHHHHIIIHHHHHII",
        0x02014B50,
        made_by,
        info.extract_version,
        info.flag_bits,
        info.compress_type,
        dos_time,
        dos_date,
        info.CRC,
        info.compress_size,
        info.file_size,
        len(name),
        len(extra),
        len(comment),
        info.volume,
        info.internal_attr,
        info.external_attr,
        info.header_offset,
    )
    return fields + name + extra + comment


def main() -> None:
    with zipfile.ZipFile(ARCHIVE, "r") as source_zip, ARCHIVE.open("rb") as source_file, TEMP.open("wb") as output:
        latest: dict[str, zipfile.ZipInfo] = {}
        for info in source_zip.infolist():
            latest[info.filename] = info
        infos = list(latest.values())
        for info in infos:
            record = raw_local_record(source_file, info)
            info.header_offset = output.tell()
            output.write(record)
        central_offset = output.tell()
        central = b"".join(central_record(info) for info in infos)
        output.write(central)
        end = struct.pack(
            "<IHHHHIIH",
            0x06054B50,
            0,
            0,
            len(infos),
            len(infos),
            len(central),
            central_offset,
            len(source_zip.comment),
        )
        output.write(end)
        output.write(source_zip.comment)
    TEMP.replace(ARCHIVE)
    with zipfile.ZipFile(ARCHIVE) as final_zip:
        print(f"Repacked {len(final_zip.infolist())} unique entries; integrity: {final_zip.testzip()}")


if __name__ == "__main__":
    main()
