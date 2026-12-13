"""Local schema-2 project scaffolding and read-only checks. Python 3.9+."""
import argparse
import hashlib
import json
import re
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

OFFICE = {".docx": "word/document.xml", ".pptx": "ppt/presentation.xml"}
TYPES = {
    "send": ".pdf .png .jpg .jpeg .docx .pptx .txt .mp4 .mov",
    "edit": ".docx .pptx .odt .odp .pages .ai .indd .idml .psd .svg .md .txt .xlsx",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def init(root):
    root.mkdir(parents=True, exist_ok=True)
    need(not any(root.iterdir()), "请选择新的空目录，已有文件不会被覆盖")
    for folder in ("send", "edit", "review", "private"):
        (root / folder).mkdir()
    data = dict(schema=2, identity={"project": root.name, "role": ""},
                scope={"web": False, "simulated": False}, levels={"L": None, "P": None},
                portrait={"status": "待沟通", "use": "", "edit": "", "choice": ""},
                stage="访谈", next="", facts=[], materials=[], questions=[], decisions=[],
                versions=[], pinned={}, checks=[], include=[], pdf_pages={}, required=[], forbidden=[])
    with (root / "project.json").open("x", encoding="utf-8") as fp:
        json.dump(data, fp, ensure_ascii=False, indent=2)
        fp.write("\n")
    print("已建立本地档案", root)


def safe(root, name, groups):
    need(isinstance(name, str), "路径必须为字符串")
    p = PurePosixPath(name)
    need(len(p.parts) >= 2 and p.parts[0] in groups and str(p) == name and
         not re.search(r'[\\:\x00-\x1f]', name) and all(
             not s.startswith((".", "~")) and s.rstrip(" .") == s and
             s.casefold() not in {"private", "node_modules", "__pycache__", "credentials", "secrets"}
             for s in p.parts), "路径无效或含内部资料 " + name)
    file = root
    for part in p.parts:
        file = file / part
        need(not file.is_symlink(), "不能使用符号链接 " + name)
    need(root in file.resolve().parents and file.is_file() and file.stat().st_size > 0,
         "文件缺失、为空或在目录外 " + name)
    return file


def compact(s):
    clean = "".join(c for c in s if unicodedata.category(c) != "Cf")
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", clean)).casefold()


def office_text(file, forbidden):
    with zipfile.ZipFile(file) as z:
        ext = file.suffix.lower()
        entries = z.namelist()
        need(OFFICE[ext] in entries and z.testzip() is None and len(entries) == len(set(entries)),
             "损坏或重复的文档部件 " + file.name)
        word = ext == ".docx"
        entry = ET.fromstring(z.read(OFFICE[ext]))
        expected = "document" if word else "presentation"
        need(entry.tag.rsplit("}", 1)[-1] == expected, "文档入口异常 " + file.name)
        pattern = r"word/(document|header\d+|footer\d+)\.xml" if word else r"ppt/slides/slide\d+\.xml"
        text, extra = [], []
        for path in entries:
            main = re.fullmatch(pattern, path)
            if not main and not re.fullmatch(r"word/(footnotes|endnotes|comments\w*)\.xml|ppt/(notesSlides|comments)/[^/]+\.xml", path):
                continue
            doc = ET.fromstring(z.read(path))
            prompted = False
            out = text if main and (not word or path == "word/document.xml") else extra
            out.append("\0")
            for node in doc.iter():
                tag = node.tag.rsplit("}", 1)[-1]
                attrs = {k.rsplit("}", 1)[-1]: v.lower() for k, v in node.attrib.items()}
                if word:
                    hidden = tag in {"vanish", "webHidden", "specVanish"} and attrs.get("val", "1") not in ("false", "0", "off")
                    tracked = tag.endswith(("PrChange", "GridChange", "PrExChange")) or tag in {
                        "del", "delText", "ins", "moveFrom", "moveTo", "comment", "commentReference",
                        "cellIns", "cellDel", "cellMerge", "numberingChange", "delInstrText",
                        "moveFromRangeStart", "moveToRangeStart", "customXmlInsRangeStart", "customXmlDelRangeStart"}
                    need(not (hidden or tracked), "发现隐藏标记、修订或批注，请在交付副本中核清 " + file.name)
                else:
                    hidden = (tag == "sld" and attrs.get("show") in ("0", "false", "off")) or attrs.get("hidden") in ("1", "true", "on")
                    need(not hidden and tag != "cm", "请核清隐藏页、对象或批注 " + file.name)
                if tag == "p":
                    out.append("\0")
                if tag == "t" and node.text and node.text.strip():
                    if main and (not word or path == "word/document.xml"):
                        text.append(node.text)
                    else:
                        extra.append(node.text)
                        if not prompted and not node.text.strip().isdigit():
                            print("需人工复核", file.name, "另含页眉页脚、脚注、备注等文字", path)
                            prompted = True
        notes = compact(" ".join(extra))
        need(not any(compact(k) in notes for k in forbidden), "附加部件含撤回内容 " + file.name)
        return " ".join(text).strip("\0 ")


def samples(root, add=(), required=True):
    # Keep the ledger outside all public directories. Re-pinning cannot hide a changed sample.
    ledger = root / ".resume-samples.json"
    stamp = root / ".resume-samples.sha256"
    need(not ledger.is_symlink() and not stamp.is_symlink(), "展示记录不能使用符号链接")
    if stamp.exists():
        need(ledger.is_file() and stamp.read_text(encoding="utf-8").strip() ==
             hashlib.sha256(ledger.read_bytes()).hexdigest(), "展示登记缺失或变化，请核对原记录和撤回授权")
    elif ledger.exists():
        print("旧展示记录无独立摘要，请先与展示历史核对，下一次 pin 会补存摘要")
    record = root / "project.json"
    need(not record.is_symlink(), "档案不能使用符号链接")
    data = json.loads(record.read_text(encoding="utf-8")) if record.exists() else {}
    need(isinstance(data, dict), "档案应为对象")
    legacy = data.get("pinned", {})
    need(isinstance(legacy, dict), "pinned 应为路径到 SHA-256 的映射")
    known = json.loads(ledger.read_text(encoding="utf-8")) if ledger.exists() else {}
    need(isinstance(known, dict), "独立展示记录应为对象")
    if not (known or legacy or add):
        need(not required and not ledger.exists(), "没有已登记的版本")
        return
    groups = ("outputs", "review", "send", "edit")
    for name, value in legacy.items():
        f = safe(root, name, groups)
        need(hashlib.sha256(f.read_bytes()).hexdigest() == value, "项目内已展示文件被改写 " + name)
    for name, value in known.items():
        f = safe(root, name, groups)
        need(hashlib.sha256(f.read_bytes()).hexdigest() == value, "展示稿已变化，先恢复原文件并另存新稿 " + name)
    if add:
        for name in add:
            f = safe(root, name, groups)
            known[name] = hashlib.sha256(f.read_bytes()).hexdigest()
        with tempfile.NamedTemporaryFile("w", dir=root, encoding="utf-8", delete=False) as fp:
            json.dump(known, fp, indent=2, ensure_ascii=False)
            fp.write("\n")
        staged = Path(fp.name)
        with tempfile.NamedTemporaryFile("w", dir=root, encoding="utf-8", delete=False) as digest:
            digest.write(hashlib.sha256(staged.read_bytes()).hexdigest() + "\n")
        Path(digest.name).replace(stamp)
        staged.replace(ledger)
    print("已核对展示稿", len(set(known) | set(legacy)), "份")


def validate(root):
    samples(root, required=False)
    record = root / "project.json"
    need(not record.is_symlink(), "档案不能使用符号链接")
    data = json.loads(record.read_text(encoding="utf-8"))
    need(isinstance(data, dict) and data.get("schema") == 2 and isinstance(data.get("scope"), dict), "请在独立目录使用 schema 2 档案")
    names = data["include"]
    need(isinstance(names, list) and names and all(isinstance(n, str) for n in names), "请列出成品路径 include")
    need(len({unicodedata.normalize("NFC", n).casefold() for n in names}) == len(names), "清单含重复路径")
    pages = data.get("pdf_pages", {})
    need(isinstance(pages, dict) and all(n in names and n.lower().endswith(".pdf") and
         type(v) is int and v > 0 for n, v in pages.items()), "预期页数应对应清单中的 PDF，且为正整数")
    for k in ("required", "forbidden"):
        terms = data.get(k, [])
        need(isinstance(terms, list) and all(isinstance(t, str) and compact(t) and "\0" not in t for t in terms), "请核对 " + k)
    files = {n: safe(root, n, TYPES) for n in names}
    levels = {PurePosixPath(n).parts[1:-1] for n in names}
    need(len(levels) == 1 and len(next(iter(levels))) <= 1, "本次成品请保持同一版本层级和版本目录名")
    folder = next(iter(levels))
    for group in TYPES:
        active = root.joinpath(group, *folder)
        need(not (root / group).is_symlink() and not active.is_symlink(), "成品目录不能是符号链接")
        if active.exists():
            need(active.is_dir(), "成品目录错误")
            for f in active.iterdir():
                if not (f.name == ".DS_Store" and not f.is_symlink() and f.is_file()):
                    need(f in files.values(), "当前成品区有清单外文件或目录，请分开 " + f.name)

    warnings = []
    for name, file in files.items():
        ext = file.suffix.lower()
        permitted = TYPES[name.split("/")[0]].split()
        if data.get("scope", {}).get("web") is True:
            permitted += [".html", ".htm"]
        need(ext in permitted, "检查投递范围与文件类型 " + name)
        text = None
        if ext == ".pdf":
            with file.open("rb") as fp:
                need(fp.read(5) == b"%PDF-", "PDF 文件头异常 " + name)
            try:
                from pypdf import PdfReader
            except ImportError:
                warnings.append(name + " 缺少 pypdf，未检查页数、正文和关键词")
                continue
            try:
                pdf = PdfReader(str(file))
                count = len(pdf.pages)
                text = "\0".join(page.extract_text() or "" for page in pdf.pages)
            except Exception as exc:
                raise ValueError("PDF 解析失败 " + name) from exc
            need(count > 0 and count == pages.get(name, count), "PDF 页数有误 " + name)
            print(name, count, "页")
        elif ext in OFFICE:
            text = office_text(file, data.get("forbidden", []))
        elif ext in (".txt", ".md"):
            text = file.read_text(encoding="utf-8")
        else:
            if ext == ".png":
                with file.open("rb") as fp:
                    need(fp.read(8) == b"\x89PNG\r\n\x1a\n", "PNG 文件头异常 " + name)
            warnings.append(name + " 请人工查画面和文字")
        if text is not None:
            t = compact(text)
            need(t.strip("\0"), "没有可提取正文，检查是否仅为整页截图 " + name)
            need(all(compact(x) in t for x in data.get("required", [])), "缺少必需字段 " + name)
            need(not any(compact(x) in t for x in data.get("forbidden", [])), "发现已撤回内容 " + name)
            if re.search(r"待填写|待补充|待确认|yourname|loremipsum|请替换", t):
                warnings.append(name + " 可能含占位文字")
    for item in warnings:
        print("需人工复核", item)
    print("完成基础检查", len(names), "个文件。请再核对事实、公开范围、渲染和实际编辑。")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["init", "check", "pin", "verify"])
    ap.add_argument("root", type=Path)
    ap.add_argument("paths", nargs="*")
    args = ap.parse_args()
    try:
        need(not args.root.is_symlink(), "工作目录不能是符号链接")
        need(bool(args.paths) == (args.action == "pin"), "仅 pin 命令需要一个或多个项目相对路径")
        root = args.root.resolve()
        if args.action in ("pin", "verify"):
            samples(root, args.paths)
        else:
            (init if args.action == "init" else validate)(root)
    except (OSError, ValueError, TypeError, KeyError, ET.ParseError, zipfile.BadZipFile) as exc:
        sys.exit("检查中止 " + str(exc))
