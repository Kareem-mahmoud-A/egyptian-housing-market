import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
"""Tiny DOM for extracting listing cards from server-rendered HTML."""
import re
from html.parser import HTMLParser

VOID = {"br", "img", "input", "meta", "link", "hr", "source", "path", "area", "base", "col", "embed", "track", "wbr"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent", "texts")

    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children = []
        self.parent = parent
        self.texts = []

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def has_class(self, needle):
        return any(needle in c for c in self.classes)

    def text(self):
        parts = list(self.texts)
        for c in self.children:
            parts.append(c.text())
        return re.sub(r"\s+", " ", "".join(parts)).strip()

    def find_all(self, pred):
        out = []
        stack = [self]
        while stack:
            n = stack.pop()
            if pred(n):
                out.append(n)
            stack.extend(reversed(n.children))
        return out

    def first(self, pred):
        for n in self.find_all(pred):
            return n
        return None


class Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {})
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if data.strip():
            self.stack[-1].texts.append(data)


def parse(chunk):
    b = Builder()
    b.feed(chunk)
    b.close()
    return b.root


def resolve_templates(article, html):
    def repl(m):
        seg = m.group(1)
        sm = re.search(r'<div hidden id="S:%s">(.*?)</div>' % re.escape(seg), html, re.S)
        return sm.group(1) if sm else ""
    return re.sub(r'<template id="P:([0-9a-f]+)"></template>', repl, article)
