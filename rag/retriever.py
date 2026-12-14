"""Tiny zero-dependency retriever for the local knowledge base.

零依赖的本地检索器：只用标准库，对中英混排都能工作。

How it works / 原理
  1. Every `kb/*.md` file is split on `## ` into chunks.
     知识库里的每个 md 按二级标题切成小块。
  2. A chunk is tokenized into latin words plus CJK character bigrams.
     分块后切成 token：英文按单词，中文按相邻两字。
  3. Chunks are ranked with BM25 (k1=1.5, b=0.75).
     用 BM25 排序，够用且十行就能写完。

Usage / 用法
  python retriever.py "reviewer 的 mode 为什么是 all"
"""

import math
import os
import re
import sys
from collections import Counter

CJK = re.compile(r"[\u3400-\u9fff]")
WORD = re.compile(r"[a-z0-9_]+")


def tokenize(text):
    """Latin words + CJK bigrams. 英文单词 + 中文二元组。"""
    text = text.lower()
    tokens = WORD.findall(text)
    chars = [ch for ch in text if CJK.match(ch)]
    tokens.extend(chars[i] + chars[i + 1] for i in range(len(chars) - 1))
    return tokens


def split_chunks(path):
    """Split one markdown file into (source, text) chunks. 按二级标题切块。"""
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    name = os.path.basename(path)
    sections = re.split(r"(?m)^## ", raw)
    chunks = []
    head = sections[0].strip()
    if head:
        chunks.append((name, head))
    for section in sections[1:]:
        heading = section.splitlines()[0].strip() if section.strip() else ""
        chunks.append((name + "#" + heading, ("## " + section).strip()))
    return chunks


class Retriever:
    def __init__(self, kb_dir, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.docs = []
        for name in sorted(os.listdir(kb_dir)):
            if name.endswith(".md"):
                self.docs.extend(split_chunks(os.path.join(kb_dir, name)))
        if not self.docs:
            raise SystemExit("knowledge base is empty / 知识库是空的: " + kb_dir)

        self.terms = [tokenize(text) for _, text in self.docs]
        self.tfs = [Counter(t) for t in self.terms]
        self.lens = [len(t) for t in self.terms]
        self.avg_len = (sum(self.lens) / len(self.lens)) or 1.0

        self.df = Counter()
        for tf in self.tfs:
            for term in tf:
                self.df[term] += 1
        self.total = len(self.docs)

    def idf(self, term):
        df = self.df.get(term, 0)
        return math.log(1 + (self.total - df + 0.5) / (df + 0.5))

    def search(self, query, k=3):
        q_terms = set(tokenize(query))
        scored = []
        for i, tf in enumerate(self.tfs):
            score = 0.0
            for term in q_terms:
                freq = tf.get(term, 0)
                if not freq:
                    continue
                norm = self.k1 * (1 - self.b + self.b * self.lens[i] / self.avg_len)
                score += self.idf(term) * freq * (self.k1 + 1) / (freq + norm)
            if score > 0:
                scored.append((score, self.docs[i]))
        scored.sort(key=lambda item: -item[0])
        return scored[:k]


def main():
    if len(sys.argv) < 2:
        print('usage: python retriever.py "your question"')
        return 1
    query = " ".join(sys.argv[1:])
    here = os.path.dirname(os.path.abspath(__file__))
    retriever = Retriever(os.path.join(here, "kb"))
    hits = retriever.search(query, k=3)
    if not hits:
        print("no hit / 没有命中")
        return 0
    for rank, (score, (source, text)) in enumerate(hits, 1):
        preview = " ".join(text.split())[:80]
        print("%d. %.2f  %s\n   %s...\n" % (rank, score, source, preview))
    return 0


if __name__ == "__main__":
    sys.exit(main())
