import math

KNOWLEDGE_DOCS = [
    {
        "id": "KB-101",
        "title": "Standard Return & Refund Policy",
        "content": "Customers can return items within 30 days of delivery for a full refund. Items must be in original condition with all packaging. Return shipping is free for Gold and Platinum tier members, while Standard members incur a $5.99 return label deduction. Refunds take 3 to 5 business days to post to the original payment method."
    },
    {
        "id": "KB-102",
        "title": "Warranty Coverage & Claims",
        "content": "All electronic devices carry a 1-year limited hardware manufacturer warranty covering defects in materials and craftsmanship. Accidental damage (spills, drops) and unauthorized modifications are not covered. Replacement claims require order verification and serial number inspection."
    },
    {
        "id": "KB-103",
        "title": "Shipping Options & Delivery Times",
        "content": "Standard shipping takes 3-5 business days. Express shipping takes 1-2 business days. Orders placed before 2:00 PM EST ship same-day. International shipping takes 7-14 business days. Tracking numbers are generated once the package is handed over to the carrier."
    },
    {
        "id": "KB-104",
        "title": "Damaged or Missing Deliveries",
        "content": "If a package arrives damaged or tracking indicates 'Delivered' but the package cannot be located, notify support within 48 hours. Our team initiates an investigation with the carrier within 24 hours. Replacements or full refunds are processed immediately if the package is confirmed lost."
    },
    {
        "id": "KB-105",
        "title": "International Orders & Customs Fees",
        "content": "Customs duties and import taxes are calculated at checkout for eligible countries (DDP). For non-DDP destinations, the recipient is responsible for duties upon parcel arrival. International delivery guarantees exclude customs inspection delays."
    }
]

def _tokenize(text: str):
    return set(text.lower().replace(",", "").replace(".", "").replace("?", "").split())

def search_policy_docs(query: str, top_k: int = 2):
    """Keyword/BM25-style relevance matcher for knowledge articles."""
    query_tokens = _tokenize(query)
    results = []

    for doc in KNOWLEDGE_DOCS:
        doc_tokens = _tokenize(doc["title"] + " " + doc["content"])
        intersection = query_tokens.intersection(doc_tokens)
        score = len(intersection) / (math.sqrt(len(query_tokens) * len(doc_tokens)) + 1e-6)
        if score > 0:
            results.append((score, doc))

    results.sort(key=lambda x: x[0], reverse=True)
    matched_docs = [item[1] for item in results[:top_k]]
    
    if not matched_docs:
        return "No specific policy document matched your inquiry. Please consult human support."

    return "\n\n".join([f"**[{doc['title']}]**\n{doc['content']}" for doc in matched_docs])