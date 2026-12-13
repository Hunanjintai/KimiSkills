# -*- coding: utf-8 -*-
"""Validate one Hunan Jintai industry+brand page without external services."""
from pathlib import Path
import argparse
import json
import re
from bs4 import BeautifulSoup

LANGS = ["en", "de", "es", "fr", "pt", "ru"]


def validate(path, lang, url, oem_count=None):
    text = path.read_text(encoding="utf-8")
    soup = BeautifulSoup(text, "html.parser")
    errors = []
    def check(condition, message):
        if not condition:
            errors.append(message)
    check(len(re.findall(r"<!DOCTYPE\s+html", text, flags=re.I)) == 1, "expected one doctype")
    check(soup.html and soup.html.get("lang") == lang, "HTML lang mismatch")
    check(len(soup.find_all("h1")) == 1, "expected one H1")
    canonical = soup.find("link", rel="canonical")
    check(canonical and canonical.get("href") == url, "canonical mismatch")
    alternates = {x.get("hreflang"): x.get("href") for x in soup.find_all("link", rel="alternate")}
    for target in LANGS:
        expected = re.sub(r"/[a-z]{2}/", f"/{target}/", url, count=1)
        check(alternates.get(target) == expected, f"hreflang mismatch: {target}")
    check(alternates.get("x-default") == re.sub(r"/[a-z]{2}/", "/en/", url, count=1), "x-default mismatch")
    banner = soup.find("section", class_="brand-application-banner")
    check(banner is not None, "localized application banner missing")
    if banner:
        image = banner.find("img")
        check(image and image.get("width") == "1600" and image.get("height") == "720", "banner dimensions missing")
        check(image and f"-{lang}-1600.jpg" in image.get("src", ""), "banner language mismatch")
        source = banner.find("source", attrs={"type": "image/webp"})
        check(source and "960w" in source.get("srcset", "") and "1600w" in source.get("srcset", ""), "responsive WebP missing")
    schemas = soup.find_all("script", attrs={"type": "application/ld+json"})
    check(len(schemas) == 1, "expected one JSON-LD block")
    if len(schemas) == 1:
        graph = json.loads(schemas[0].string).get("@graph", [])
        check([x.get("@type") for x in graph] == ["CollectionPage", "BreadcrumbList", "ItemList", "FAQPage"], "schema graph mismatch")
        check(not any(x.get("offers") for x in graph), "unsupported Offer")
        if len(graph) == 4:
            questions = [x["name"] for x in graph[3].get("mainEntity", [])]
            visible = [x.get_text(" ", strip=True) for x in soup.select("article.d5-article h3")]
            check(questions == visible and 3 <= len(questions) <= 5, "FAQ schema differs from visible H3")
            if oem_count is not None:
                check(graph[2].get("numberOfItems") == oem_count and len(graph[2].get("itemListElement", [])) == oem_count, "ItemList OEM count mismatch")
    if oem_count is not None:
        article = soup.find("article", class_="d5-article")
        rows = article.find("table").find_all("tr")[1:] if article and article.find("table") else []
        check(len(rows) == oem_count, "visible OEM row count mismatch")
    for forbidden in ["publication_approved", "locked_for_candidate", "not yet approved for production", "in stock", "certified original"]:
        check(forbidden not in text, "forbidden/internal text: " + forbidden)
    return {"file": str(path), "language": lang, "url": url, "errors": errors, "pass": not errors}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("html_file", type=Path)
    parser.add_argument("--lang", required=True, choices=LANGS)
    parser.add_argument("--url", required=True)
    parser.add_argument("--oem-count", type=int)
    args = parser.parse_args()
    result = validate(args.html_file, args.lang, args.url, args.oem_count)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["pass"] else 1)


if __name__ == "__main__":
    main()
