#!/usr/bin/env python3
import argparse
import json
import sys
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError


def translate(text, pair):
    query = urlencode({"q": text, "langpair": pair})
    try:
        with urlopen("https://api.mymemory.translated.net/get?" + query, timeout=15) as response:
            data = json.load(response)
        if data.get("quotaFinished") or str(data["responseStatus"]) == "429":
            sys.exit("translate: исчерпан лимит MyMemory. Попробуй позже.")
        if str(data["responseStatus"]) != "200":
            sys.exit("translate: " + str(data.get("responseDetails") or "Ошибка MyMemory"))
        result = data["responseData"]["translatedText"]
        if not isinstance(result, str):
            raise ValueError()
        return result
    except HTTPError as error:
        sys.exit(f"translate: MyMemory вернул HTTP {error.code}")
    except OSError:
        sys.exit("translate: не удалось подключиться к MyMemory. Проверь интернет.")
    except (ValueError, KeyError, TypeError, AttributeError):
        sys.exit("translate: неожиданный ответ MyMemory.")


def chunks(line):
    while line:
        part = line[:500].encode()[:500].decode(errors="ignore")
        if len(part) < len(line) and part.rfind(" ") > 0:
            part = part[:part.rfind(" ") + 1]
        yield part
        line = line[len(part):]


def main():
    parser = argparse.ArgumentParser(description="Перевод с русского на английский через MyMemory.")
    parser.add_argument("-r", "--reverse", action="store_true", help="с английского на русский")
    parser.add_argument("text", nargs="*", metavar="ТЕКСТ")
    args = parser.parse_args()
    pair = "en|ru" if args.reverse else "ru|en"
    lines = [" ".join(args.text)] if args.text else sys.stdin
    if not args.text and sys.stdin.isatty():
        print("Вводи по одной строке. Ctrl+D для выхода.", file=sys.stderr)
    for line in lines:
        output = []
        for part in chunks(line.rstrip("\n")):
            body = part.strip()
            output.append(part.replace(body, translate(body, pair), 1) if body else part)
        print("".join(output))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
