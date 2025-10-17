class ResearchModule:
    def search_papers(self, query: str) -> dict:
        return {"status": "ok", "results": [], "query": query}
