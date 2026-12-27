import re
import numpy as np
from sentence_transformers import SentenceTransformer
from ingest import load_documents


class RetrievalEngine:

    def __init__(self):
        self.chunks = load_documents()

        if not self.chunks:
            raise ValueError("No document chunks found.")

        self.model = SentenceTransformer("all-MiniLM-L6-v2")

        texts = [
            chunk["source"] + "\n" + chunk["text"]
            for chunk in self.chunks
        ]

        self.embeddings = self.model.encode(
            texts,
            normalize_embeddings=True
        )

    def similarity(self, query):
        embedding = self.model.encode(
            query,
            normalize_embeddings=True
        )

        return np.dot(self.embeddings, embedding)

    def search(self, query, top_k=5):
        scores = self.similarity(query)

        products = [
            product for product in ["SM57", "SM58"]
            if re.search(rf"\b{product}\b", query, re.IGNORECASE)
        ]

        if products:
            groups = [
                [
                    i for i, chunk in enumerate(self.chunks)
                    if product in chunk["source"].upper()
                ]
                for product in products
            ]
        else:
            groups = [list(range(len(self.chunks)))]

        specifications = [
            (
                "frequency response",
                r"frequency\s+response",
                r"\d[\d,.]*\s*k?Hz"
            ),
            (
                "impedance",
                r"impedance",
                r"\d[\d,.]*\s*(?:Ω|ohms?)"
            ),
            (
                "sensitivity",
                r"sensitivity",
                r"dBV|mV"
            ),
            (
                "polar pattern",
                r"polar\s+pattern",
                r"cardioid|omnidirectional"
            )
        ]

        selected = []

        for name, label, units in specifications:

            if not re.search(label, query, re.IGNORECASE):
                continue

            spec_scores = self.similarity(name)

            for group in groups:

                def rank(index):
                    text = self.chunks[index]["text"]

                    matches = list(
                        re.finditer(label, text, re.IGNORECASE)
                    )

                    has_value = any(
                        re.search(
                            units,
                            text[m.end():m.end() + 180],
                            re.IGNORECASE
                        )
                        for m in matches
                    )

                    return (
                        has_value,
                        bool(matches),
                        spec_scores[index]
                    )

                if group:
                    best = max(group, key=rank)

                    if best not in selected:
                        selected.append(best)

        ranked_groups = [
            sorted(
                group,
                key=lambda i: scores[i],
                reverse=True
            )
            for group in groups
        ]

        while len(selected) < top_k and any(ranked_groups):

            for group in ranked_groups:

                if group and len(selected) < top_k:
                    index = group.pop(0)

                    if index not in selected:
                        selected.append(index)

        results = []

        for index in selected[:top_k]:
            result = self.chunks[index].copy()
            result["score"] = float(scores[index])
            results.append(result)

        return results