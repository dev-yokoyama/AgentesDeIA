from pathlib import Path
import re
import unicodedata


DEFAULT_KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"


def normalize(text):
    text = unicodedata.normalize("NFKD", str(text).lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9_+#.-]{2,}", text))


class KnowledgeBase:
    def __init__(self, knowledge_dir=None):
        self.root = Path(knowledge_dir or DEFAULT_KNOWLEDGE_DIR)
        self.documents = self._load_documents()

    def _load_documents(self):
        documents = []

        if not self.root.exists():
            return documents

        for path in sorted(self.root.rglob("*.md")):
            try:
                content = path.read_text(encoding="utf-8")
            except OSError:
                continue

            sections = [
                section.strip()
                for section in re.split(r"\n\s*\n", content)
                if section.strip()
            ]

            for index, section in enumerate(sections):
                if section.startswith("# "):
                    continue

                title = path.stem.replace("_", " ").title()

                documents.append({
                    "title": title,
                    "file": str(path.relative_to(self.root)),
                    "content": section,
                    "tokens": normalize(section),
                })

        return documents

    def search(self, query, limit=3):
        query_tokens = normalize(query)

        if not query_tokens:
            return []

        results = []

        for document in self.documents:
            overlap = query_tokens & document["tokens"]

            if not overlap:
                continue

            score = len(overlap) / max(len(query_tokens), 1)

            if score <= 0:
                continue

            results.append({
                "title": document["title"],
                "file": document["file"],
                "content": document["content"][:1200],
                "score": round(score, 3),
            })

        results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return results[:limit]

    def enrich_findings(self, findings):
        enriched = []

        for finding in findings:
            query = " ".join([
                str(finding.get("rule_id", "")),
                str(finding.get("title", "")),
                str(finding.get("description", "")),
                str(finding.get("recommendation", "")),
            ])

            references = self.search(query, limit=2)

            enriched.append({
                **finding,
                "knowledge_references": references,
            })

        return enriched

    def stats(self):
        return {
            "documents": len(self.documents),
            "knowledge_directory": str(self.root),
        }
