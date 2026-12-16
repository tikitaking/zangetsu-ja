"""Unofficial Japanese-only Mihon extension index. Metadata only."""
import argparse
import gzip
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from google.protobuf import descriptor_pool, message_factory, json_format

UPSTREAM = "https://raw.githubusercontent.com/keiyoushi/extensions/repo/index.json"
KEY = "9add655a78e96c4ec7a53ef89dccb557cb5d767489fac5e785d671a5a75d4da2"
# Wire schema from Keiyoushi extensions-source/.github/scripts/index_pb2.py
SCHEMA = b'\n\x0bindex.proto\"\xcd\x01\n\x05Index\x12\x0c\n\x04name\x18\x01 \x01(\t\x12\x12\n\nbadgeLabel\x18\x02 \x01(\t\x12\x12\n\nsigningKey\x18\x03 \x01(\t\x12\x19\n\x07\x63ontact\x18\x04 \x01(\x0b\x32\x08.Contact\x12\x14\n\x07iconUrl\x18\x05 \x01(\tH\x01\x88\x01\x01\x12\'\n\rextensionList\x18\x65 \x01(\x0b\x32\x0e.ExtensionListH\x00\x12\x1a\n\x10\x65xtensionListUrl\x18\x66 \x01(\tH\x00\x42\x0c\n\nextensionsB\n\n\x08_iconUrl\"<\n\x07\x43ontact\x12\x0f\n\x07website\x18\x01 \x01(\t\x12\x14\n\x07\x64iscord\x18\x02 \x01(\tH\x00\x88\x01\x01\x42\n\n\x08_discord\"/\n\rExtensionList\x12\x1e\n\nextensions\x18\x01 \x03(\x0b\x32\n.Extension\"\xd0\x01\n\tExtension\x12\x0c\n\x04name\x18\x01 \x01(\t\x12\x13\n\x0bpackageName\x18\x02 \x01(\t\x12\x1d\n\tresources\x18\x03 \x01(\x0b\x32\n.Resources\x12\x14\n\x0c\x65xtensionLib\x18\x04 \x01(\t\x12\x13\n\x0bversionCode\x18\x05 \x01(\x03\x12\x13\n\x0bversionName\x18\x06 \x01(\t\x12\'\n\x0e\x63ontentWarning\x18\x07 \x01(\x0e\x32\x0f.ContentWarning\x12\x18\n\x07sources\x18\x08 \x03(\x0b\x32\x07.Source\"=\n\tResources\x12\x0e\n\x06\x61pkUrl\x18\x01 \x01(\t\x12\x0f\n\x07iconUrl\x18\x02 \x01(\t\x12\x0f\n\x06jarUrl\x18\xf5\x03 \x01(\t\"{\n\x06Source\x12\n\n\x02id\x18\x01 \x01(\x03\x12\x0c\n\x04name\x18\x02 \x01(\t\x12\x10\n\x08language\x18\x03 \x01(\t\x12\x0f\n\x07homeUrl\x18\x04 \x01(\t\x12\x12\n\nmirrorUrls\x18\x05 \x03(\t\x12\x14\n\x07message\x18\x07 \x01(\tH\x00\x88\x01\x01\x42\n\n\x08_message*\x80\x01\n\x0e\x43ontentWarning\x12\x1f\n\x1b\x43ONTENT_WARNING_UNSPECIFIED\x10\x00\x12\x18\n\x14\x43ONTENT_WARNING_SAFE\x10\x01\x12\x19\n\x15\x43ONTENT_WARNING_MIXED\x10\x02\x12\x18\n\x14\x43ONTENT_WARNING_NSFW\x10\x03\x62\x06proto3'
pool = descriptor_pool.DescriptorPool()
pool.AddSerializedFile(SCHEMA)
Index = message_factory.GetMessageClass(pool.FindMessageTypeByName("Index"))

def fetch():
    with urlopen(Request(UPSTREAM, headers={"User-Agent":"Japanese-index/1.0"}), timeout=60) as response:
        body = response.read(16 * 1024 * 1024 + 1)
    if len(body) > 16 * 1024 * 1024:
        raise ValueError("Upstream index too large")
    return json.loads(body)

def filter_index(raw, repository, minimum=1):
    if raw.get("signingKey") != KEY:
        raise ValueError("Upstream signing fingerprint changed")
    entries = raw["extensionList"]["extensions"]
    if not isinstance(entries, list) or not entries:
        raise ValueError("Invalid upstream index")
    selected = []
    packages = set()
    for ext in entries:
        sources = ext.get("sources")
        if not isinstance(sources, list) or not sources or not all(s.get("language") == "ja" for s in sources):
            continue
        pkg = ext["packageName"]
        if not pkg or pkg in packages:
            raise ValueError("Duplicate or missing package")
        packages.add(pkg)
        apk = urlsplit(ext["resources"]["apkUrl"])
        if (apk.scheme, apk.netloc) != ("https", "github.com") or not apk.path.startswith("/keiyoushi/extensions/releases/download/") or not apk.path.endswith(".apk"):
            raise ValueError("Unexpected APK URL")
        selected.append(ext)
    if len(selected) < minimum:
        raise ValueError("Unexpected catalog shrink; keep previous index")
    selected.sort(key=lambda e: e["packageName"])
    result = {
        "name": "Japanese extensions (unofficial)",
        "badgeLabel": "JA",
        "signingKey": KEY,
        "contact": {"website": "https://github.com/" + repository},
        "extensionList": {"extensions": selected},
    }
    msg = json_format.ParseDict(result, Index(), ignore_unknown_fields=False)
    blob = gzip.compress(msg.SerializeToString(deterministic=True), mtime=0)
    if Index.FromString(gzip.decompress(blob)) != msg:
        raise ValueError("Protobuf round-trip failed")
    return result, blob, len(entries)

def generate(raw, repository, output=Path(".")):
    output = Path(output)
    old = output / "index.json"
    minimum = 1
    if old.exists():
        old_count = len(json.loads(old.read_text(encoding="utf-8"))["extensionList"]["extensions"])
        minimum = max(1, (old_count * 7 + 9) // 10)
    result, blob, total = filter_index(raw, repository, minimum)
    meta = {"index_v2": f"https://raw.githubusercontent.com/{repository}/main/index.pb",
            "meta": {"name": result["name"], "website": "https://github.com/" + repository, "signingKeyFingerprint": KEY}}
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "index.pb").write_bytes(blob)
    (output / "repo.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Japanese-only packages: {len(result['extensionList']['extensions'])} / {total}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repository", required=True)
    p.add_argument("--input", type=Path)
    p.add_argument("--output", type=Path, default=Path("."))
    args = p.parse_args()
    generate(json.loads(args.input.read_text(encoding="utf-8")) if args.input else fetch(), args.repository, args.output)
