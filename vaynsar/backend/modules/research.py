"""
Research Assistant Module for VAYNSAR
Academic research, paper analysis, and knowledge synthesis
"""

import asyncio
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class Paper:
    """Research paper representation"""
    
    def __init__(
        self,
        title: str,
        authors: List[str],
        abstract: str,
        url: str,
        published_date: datetime,
        arxiv_id: Optional[str] = None
    ):
        self.title = title
        self.authors = authors
        self.abstract = abstract
        self.url = url
        self.published_date = published_date
        self.arxiv_id = arxiv_id
    
    def to_dict(self):
        return {
            "title": self.title,
            "authors": self.authors,
            "abstract": self.abstract,
            "url": self.url,
            "published_date": self.published_date.isoformat(),
            "arxiv_id": self.arxiv_id
        }


class PaperSearchEngine:
    """
    Search and retrieve academic papers
    """
    
    def __init__(self):
        self.arxiv_base_url = "http://export.arxiv.org/api/query"
    
    async def search_arxiv(
        self,
        query: str,
        max_results: int = 10,
        sort_by: str = "relevance"
    ) -> List[Paper]:
        """
        Search ArXiv for papers
        
        Args:
            query: Search query
            max_results: Maximum number of results
            sort_by: Sort order (relevance, lastUpdatedDate, submittedDate)
            
        Returns:
            List of papers
        """
        try:
            import aiohttp
            import xml.etree.ElementTree as ET
            
            params = {
                "search_query": query,
                "max_results": max_results,
                "sortBy": sort_by,
                "sortOrder": "descending"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.arxiv_base_url, params=params) as resp:
                    if resp.status != 200:
                        logger.error(f"ArXiv search failed: {resp.status}")
                        return []
                    
                    content = await resp.text()
                    root = ET.fromstring(content)
                    
                    papers = []
                    namespace = {"atom": "http://www.w3.org/2005/Atom"}
                    
                    for entry in root.findall("atom:entry", namespace):
                        title = entry.find("atom:title", namespace).text.strip()
                        
                        authors = []
                        for author in entry.findall("atom:author", namespace):
                            name = author.find("atom:name", namespace).text
                            authors.append(name)
                        
                        abstract = entry.find("atom:summary", namespace).text.strip()
                        url = entry.find("atom:id", namespace).text
                        
                        published = entry.find("atom:published", namespace).text
                        published_date = datetime.fromisoformat(published.replace("Z", "+00:00"))
                        
                        arxiv_id = url.split("/")[-1]
                        
                        paper = Paper(title, authors, abstract, url, published_date, arxiv_id)
                        papers.append(paper)
                    
                    logger.info(f"Found {len(papers)} papers on ArXiv")
                    return papers
        
        except Exception as e:
            logger.error(f"Error searching ArXiv: {e}")
            return []
    
    async def search_google_scholar(
        self,
        query: str,
        max_results: int = 10
    ) -> List[Dict]:
        """
        Search Google Scholar
        Note: Requires scholarly library and may need proxies
        
        Args:
            query: Search query
            max_results: Maximum results
            
        Returns:
            List of paper metadata
        """
        try:
            from scholarly import scholarly
            
            search_query = scholarly.search_pubs(query)
            results = []
            
            for i, pub in enumerate(search_query):
                if i >= max_results:
                    break
                
                results.append({
                    "title": pub.get("bib", {}).get("title", ""),
                    "authors": pub.get("bib", {}).get("author", []),
                    "abstract": pub.get("bib", {}).get("abstract", ""),
                    "url": pub.get("pub_url", ""),
                    "year": pub.get("bib", {}).get("pub_year", ""),
                    "citations": pub.get("num_citations", 0)
                })
            
            logger.info(f"Found {len(results)} papers on Google Scholar")
            return results
        
        except ImportError:
            logger.error("scholarly library not installed")
            return []
        except Exception as e:
            logger.error(f"Error searching Google Scholar: {e}")
            return []


class PaperAnalyzer:
    """
    Analyze and summarize research papers
    """
    
    def __init__(self, nlp_model=None):
        self.nlp_model = nlp_model
    
    async def extract_pdf_text(self, pdf_path: str) -> str:
        """
        Extract text from PDF
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        try:
            import PyPDF2
            
            text = []
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    text.append(page.extract_text())
            
            full_text = "\n".join(text)
            logger.info(f"Extracted {len(full_text)} characters from PDF")
            return full_text
        
        except ImportError:
            logger.error("PyPDF2 not installed")
            return ""
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            return ""
    
    async def summarize_paper(self, text: str, max_length: int = 500) -> str:
        """
        Generate summary of paper
        
        Args:
            text: Paper text
            max_length: Maximum summary length
            
        Returns:
            Summary text
        """
        if self.nlp_model:
            # Use LLM for summarization
            prompt = f"Summarize the following research paper in {max_length} words or less:\n\n{text[:4000]}"
            # Implementation would use the NLP engine
            return "Summary would be generated here"
        else:
            # Simple extractive summary
            sentences = text.split(". ")
            return ". ".join(sentences[:5]) + "."
    
    async def extract_key_findings(self, text: str) -> List[str]:
        """
        Extract key findings from paper
        
        Args:
            text: Paper text
            
        Returns:
            List of key findings
        """
        # Look for common result indicators
        indicators = [
            "we found that",
            "our results show",
            "we demonstrate",
            "we conclude",
            "in conclusion",
            "results indicate"
        ]
        
        findings = []
        sentences = text.split(". ")
        
        for sentence in sentences:
            if any(ind in sentence.lower() for ind in indicators):
                findings.append(sentence.strip())
        
        return findings[:10]  # Top 10 findings
    
    async def extract_methodology(self, text: str) -> str:
        """Extract methodology section"""
        # Simple heuristic: look for "method" section
        text_lower = text.lower()
        
        method_start = text_lower.find("method")
        if method_start == -1:
            method_start = text_lower.find("experiment")
        
        if method_start == -1:
            return "Methodology section not found"
        
        # Get next 1000 characters
        method_text = text[method_start:method_start+1000]
        return method_text


class CitationManager:
    """
    Manage citations and references
    """
    
    def __init__(self):
        self.citations: Dict[str, Dict] = {}
    
    def add_citation(
        self,
        key: str,
        title: str,
        authors: List[str],
        year: int,
        venue: str = "",
        doi: str = ""
    ):
        """Add citation to database"""
        self.citations[key] = {
            "title": title,
            "authors": authors,
            "year": year,
            "venue": venue,
            "doi": doi
        }
    
    def format_citation(self, key: str, style: str = "apa") -> str:
        """
        Format citation in specified style
        
        Args:
            key: Citation key
            style: Citation style (apa, mla, chicago, ieee)
            
        Returns:
            Formatted citation
        """
        if key not in self.citations:
            return ""
        
        cit = self.citations[key]
        
        if style == "apa":
            authors_str = ", ".join(cit["authors"][:3])
            if len(cit["authors"]) > 3:
                authors_str += ", et al."
            
            return f"{authors_str} ({cit['year']}). {cit['title']}. {cit['venue']}."
        
        elif style == "ieee":
            authors_str = ", ".join([f"{a.split()[0][0]}. {a.split()[-1]}" for a in cit["authors"][:3]])
            return f"{authors_str}, \"{cit['title']},\" {cit['venue']}, {cit['year']}."
        
        return str(cit)
    
    def export_bibtex(self, output_path: str):
        """Export citations to BibTeX format"""
        with open(output_path, 'w') as f:
            for key, cit in self.citations.items():
                f.write(f"@article{{{key},\n")
                f.write(f"  title={{{cit['title']}}},\n")
                f.write(f"  author={{{' and '.join(cit['authors'])}}},\n")
                f.write(f"  year={{{cit['year']}}},\n")
                f.write(f"  journal={{{cit['venue']}}}\n")
                f.write("}\n\n")
        
        logger.info(f"Exported {len(self.citations)} citations to {output_path}")


class LiteratureReview:
    """
    Automated literature review generator
    """
    
    def __init__(self, search_engine: PaperSearchEngine):
        self.search_engine = search_engine
    
    async def conduct_review(
        self,
        topic: str,
        num_papers: int = 20
    ) -> Dict:
        """
        Conduct automated literature review
        
        Args:
            topic: Research topic
            num_papers: Number of papers to review
            
        Returns:
            Review results
        """
        logger.info(f"Conducting literature review on: {topic}")
        
        # Search for papers
        papers = await self.search_engine.search_arxiv(topic, max_results=num_papers)
        
        # Analyze papers
        themes = {}
        years = {}
        authors = {}
        
        for paper in papers:
            # Track publication years
            year = paper.published_date.year
            years[year] = years.get(year, 0) + 1
            
            # Track authors
            for author in paper.authors:
                authors[author] = authors.get(author, 0) + 1
            
            # Extract themes from abstracts (simple keyword extraction)
            abstract_lower = paper.abstract.lower()
            keywords = ["machine learning", "deep learning", "neural network", 
                       "algorithm", "optimization", "classification"]
            for kw in keywords:
                if kw in abstract_lower:
                    themes[kw] = themes.get(kw, 0) + 1
        
        # Generate summary
        review = {
            "topic": topic,
            "papers_analyzed": len(papers),
            "date_range": f"{min(years.keys())}-{max(years.keys())}" if years else "N/A",
            "top_themes": sorted(themes.items(), key=lambda x: x[1], reverse=True)[:5],
            "top_authors": sorted(authors.items(), key=lambda x: x[1], reverse=True)[:10],
            "yearly_distribution": years,
            "papers": [p.to_dict() for p in papers]
        }
        
        logger.info(f"Literature review complete: {len(papers)} papers analyzed")
        return review


class ResearchAssistant:
    """
    Main research assistant module
    """
    
    def __init__(self):
        self.search_engine = PaperSearchEngine()
        self.analyzer = PaperAnalyzer()
        self.citation_manager = CitationManager()
        self.literature_review = LiteratureReview(self.search_engine)
    
    async def search_papers(self, query: str, source: str = "arxiv") -> List:
        """
        Search for papers
        
        Args:
            query: Search query
            source: Source (arxiv, scholar)
            
        Returns:
            List of papers
        """
        if source == "arxiv":
            papers = await self.search_engine.search_arxiv(query)
            return [p.to_dict() for p in papers]
        elif source == "scholar":
            return await self.search_engine.search_google_scholar(query)
        else:
            return []
    
    async def analyze_paper(self, pdf_path: str) -> Dict:
        """
        Analyze research paper
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Analysis results
        """
        text = await self.analyzer.extract_pdf_text(pdf_path)
        
        if not text:
            return {"error": "Failed to extract text"}
        
        summary = await self.analyzer.summarize_paper(text)
        findings = await self.analyzer.extract_key_findings(text)
        methodology = await self.analyzer.extract_methodology(text)
        
        return {
            "summary": summary,
            "key_findings": findings,
            "methodology": methodology,
            "word_count": len(text.split())
        }
    
    async def conduct_literature_review(self, topic: str) -> Dict:
        """Conduct literature review"""
        return await self.literature_review.conduct_review(topic)
    
    async def generate_hypothesis(self, context: str, data: List) -> List[str]:
        """
        Generate research hypotheses from data patterns
        
        Args:
            context: Research context
            data: Observed data patterns
            
        Returns:
            List of potential hypotheses
        """
        # This would use LLM to generate hypotheses
        # For now, return placeholder
        hypotheses = [
            "Hypothesis 1: Based on the observed pattern...",
            "Hypothesis 2: The data suggests that...",
            "Hypothesis 3: There appears to be a correlation between..."
        ]
        
        logger.info(f"Generated {len(hypotheses)} hypotheses")
        return hypotheses


if __name__ == "__main__":
    # Test research assistant
    async def test_research():
        assistant = ResearchAssistant()
        
        # Search papers
        papers = await assistant.search_papers("artificial intelligence", source="arxiv")
        print(f"Found {len(papers)} papers")
        
        if papers:
            print(f"\nFirst paper: {papers[0]['title']}")
            print(f"Authors: {', '.join(papers[0]['authors'][:3])}")
        
        # Conduct literature review
        review = await assistant.conduct_literature_review("machine learning")
        print(f"\nLiterature review: {review['papers_analyzed']} papers")
        print(f"Top themes: {review['top_themes'][:3]}")
    
    asyncio.run(test_research())
