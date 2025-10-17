"""
Research Module
Handles research assistance, paper analysis, and knowledge management
"""

import asyncio
import logging
import aiohttp
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import re
from pathlib import Path

logger = logging.getLogger(__name__)

class ResearchModule:
    """Research assistance and knowledge management module"""
    
    def __init__(self):
        self.arxiv_api = "http://export.arxiv.org/api/query"
        self.papers_cache = {}
        self.research_topics = []
        self.saved_papers = []
        self.research_notes = {}
        
    async def initialize(self):
        """Initialize research module"""
        try:
            # Load saved research data
            await self._load_research_data()
            
            logger.info("✅ Research module initialized")
        
        except Exception as e:
            logger.error(f"❌ Failed to initialize Research module: {e}")
    
    async def _load_research_data(self):
        """Load saved research data"""
        # This would load from database or files
        self.research_topics = ["AI", "Machine Learning", "Computer Vision", "NLP"]
        self.saved_papers = []
    
    async def handle_command(self, intent: str, entities: Dict[str, List[str]], params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle research commands"""
        try:
            if intent == "research" or "research" in str(entities):
                action = entities.get("action", ["search"])[0].lower()
                
                if action in ["search", "find", "look up"]:
                    query = params.get("query", " ".join(entities.get("topic", ["AI"])))
                    return await self.search_papers(query)
                elif action in ["analyze", "summarize"]:
                    paper_id = params.get("paper_id")
                    return await self.analyze_paper(paper_id)
                elif action in ["save", "bookmark"]:
                    paper_id = params.get("paper_id")
                    return await self.save_paper(paper_id)
                elif action in ["list", "show"]:
                    return await self.list_saved_papers()
                elif action in ["notes", "add notes"]:
                    paper_id = params.get("paper_id")
                    notes = params.get("notes", "")
                    return await self.add_notes(paper_id, notes)
                else:
                    return {
                        "success": False,
                        "message": f"Unknown research action: {action}"
                    }
            
            return {
                "success": False,
                "message": "Not a research command"
            }
        
        except Exception as e:
            logger.error(f"Error handling research command: {e}")
            return {
                "success": False,
                "message": f"Error handling research command: {str(e)}"
            }
    
    async def search_papers(self, query: str, max_results: int = 10) -> Dict[str, Any]:
        """Search for research papers using ArXiv API"""
        try:
            # Check cache first
            cache_key = f"search_{query}_{max_results}"
            if cache_key in self.papers_cache:
                cached_result = self.papers_cache[cache_key]
                if datetime.now() - cached_result["timestamp"] < timedelta(hours=1):
                    return cached_result["data"]
            
            # Search ArXiv
            search_params = {
                "search_query": f"all:{query}",
                "start": 0,
                "max_results": max_results,
                "sortBy": "relevance",
                "sortOrder": "descending"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.arxiv_api, params=search_params) as response:
                    if response.status == 200:
                        content = await response.text()
                        papers = self._parse_arxiv_response(content)
                        
                        result = {
                            "success": True,
                            "query": query,
                            "papers": papers,
                            "count": len(papers)
                        }
                        
                        # Cache result
                        self.papers_cache[cache_key] = {
                            "data": result,
                            "timestamp": datetime.now()
                        }
                        
                        return result
                    else:
                        return {
                            "success": False,
                            "message": f"ArXiv API error: {response.status}"
                        }
        
        except Exception as e:
            logger.error(f"Error searching papers: {e}")
            return {
                "success": False,
                "message": f"Error searching papers: {str(e)}"
            }
    
    def _parse_arxiv_response(self, content: str) -> List[Dict[str, Any]]:
        """Parse ArXiv API response"""
        papers = []
        
        # Simple XML parsing (would use proper XML parser in production)
        entries = re.findall(r'<entry>(.*?)</entry>', content, re.DOTALL)
        
        for entry in entries:
            try:
                # Extract paper information
                title_match = re.search(r'<title>(.*?)</title>', entry)
                title = title_match.group(1).strip() if title_match else "Unknown Title"
                
                summary_match = re.search(r'<summary>(.*?)</summary>', entry)
                summary = summary_match.group(1).strip() if summary_match else "No summary available"
                
                authors_match = re.findall(r'<name>(.*?)</name>', entry)
                authors = authors_match if authors_match else ["Unknown Author"]
                
                published_match = re.search(r'<published>(.*?)</published>', entry)
                published = published_match.group(1).strip() if published_match else "Unknown Date"
                
                link_match = re.search(r'<id>(.*?)</id>', entry)
                link = link_match.group(1).strip() if link_match else ""
                
                paper = {
                    "title": title,
                    "authors": authors,
                    "summary": summary,
                    "published": published,
                    "link": link,
                    "id": link.split("/")[-1] if link else f"paper_{len(papers)}"
                }
                
                papers.append(paper)
            
            except Exception as e:
                logger.error(f"Error parsing paper entry: {e}")
                continue
        
        return papers
    
    async def analyze_paper(self, paper_id: str) -> Dict[str, Any]:
        """Analyze a research paper"""
        try:
            # Find paper in cache or saved papers
            paper = None
            for cached_papers in self.papers_cache.values():
                for p in cached_papers["data"].get("papers", []):
                    if p["id"] == paper_id:
                        paper = p
                        break
                if paper:
                    break
            
            if not paper:
                return {
                    "success": False,
                    "message": f"Paper {paper_id} not found"
                }
            
            # Analyze paper content
            analysis = {
                "title": paper["title"],
                "authors": paper["authors"],
                "key_concepts": self._extract_key_concepts(paper["summary"]),
                "summary": self._generate_summary(paper["summary"]),
                "relevance_score": self._calculate_relevance(paper["summary"]),
                "research_areas": self._identify_research_areas(paper["summary"]),
                "methodology": self._identify_methodology(paper["summary"]),
                "limitations": self._identify_limitations(paper["summary"]),
                "future_work": self._identify_future_work(paper["summary"])
            }
            
            return {
                "success": True,
                "paper_id": paper_id,
                "analysis": analysis
            }
        
        except Exception as e:
            logger.error(f"Error analyzing paper: {e}")
            return {
                "success": False,
                "message": f"Error analyzing paper: {str(e)}"
            }
    
    def _extract_key_concepts(self, text: str) -> List[str]:
        """Extract key concepts from paper text"""
        # Simple keyword extraction (would use NLP in production)
        keywords = ["machine learning", "deep learning", "neural network", "algorithm", 
                   "model", "data", "training", "accuracy", "performance", "optimization"]
        
        found_concepts = []
        text_lower = text.lower()
        
        for keyword in keywords:
            if keyword in text_lower:
                found_concepts.append(keyword)
        
        return found_concepts[:10]  # Top 10 concepts
    
    def _generate_summary(self, text: str) -> str:
        """Generate summary of paper text"""
        # Simple summarization (would use proper NLP in production)
        sentences = text.split('.')
        if len(sentences) > 3:
            return '. '.join(sentences[:3]) + '.'
        return text
    
    def _calculate_relevance(self, text: str) -> float:
        """Calculate relevance score for paper"""
        # Simple relevance calculation based on keywords
        relevance_keywords = ["novel", "new", "improved", "better", "state-of-the-art", "breakthrough"]
        text_lower = text.lower()
        
        score = 0.5  # Base score
        for keyword in relevance_keywords:
            if keyword in text_lower:
                score += 0.1
        
        return min(score, 1.0)
    
    def _identify_research_areas(self, text: str) -> List[str]:
        """Identify research areas from paper text"""
        areas = {
            "Computer Vision": ["image", "vision", "visual", "camera", "object detection"],
            "NLP": ["language", "text", "speech", "natural language", "nlp"],
            "Robotics": ["robot", "robotic", "autonomous", "navigation", "manipulation"],
            "AI": ["artificial intelligence", "ai", "intelligent", "smart"],
            "Machine Learning": ["learning", "training", "model", "algorithm", "neural"]
        }
        
        identified_areas = []
        text_lower = text.lower()
        
        for area, keywords in areas.items():
            if any(keyword in text_lower for keyword in keywords):
                identified_areas.append(area)
        
        return identified_areas
    
    def _identify_methodology(self, text: str) -> List[str]:
        """Identify research methodology"""
        methodologies = {
            "Experimental": ["experiment", "experimental", "test", "testing"],
            "Theoretical": ["theoretical", "theory", "mathematical", "proof"],
            "Simulation": ["simulation", "simulated", "synthetic", "virtual"],
            "Survey": ["survey", "review", "comparison", "analysis"],
            "Case Study": ["case study", "real-world", "practical", "application"]
        }
        
        identified_methods = []
        text_lower = text.lower()
        
        for method, keywords in methodologies.items():
            if any(keyword in text_lower for keyword in keywords):
                identified_methods.append(method)
        
        return identified_methods
    
    def _identify_limitations(self, text: str) -> List[str]:
        """Identify paper limitations"""
        limitation_keywords = ["limitation", "constraint", "restriction", "challenge", 
                              "difficulty", "problem", "issue", "drawback"]
        
        limitations = []
        text_lower = text.lower()
        
        for keyword in limitation_keywords:
            if keyword in text_lower:
                # Extract sentence containing limitation
                sentences = text.split('.')
                for sentence in sentences:
                    if keyword in sentence.lower():
                        limitations.append(sentence.strip())
                        break
        
        return limitations[:5]  # Top 5 limitations
    
    def _identify_future_work(self, text: str) -> List[str]:
        """Identify future work suggestions"""
        future_keywords = ["future work", "future research", "future direction", 
                          "future study", "future investigation", "future development"]
        
        future_work = []
        text_lower = text.lower()
        
        for keyword in future_keywords:
            if keyword in text_lower:
                # Extract sentence containing future work
                sentences = text.split('.')
                for sentence in sentences:
                    if keyword in sentence.lower():
                        future_work.append(sentence.strip())
                        break
        
        return future_work[:5]  # Top 5 future work items
    
    async def save_paper(self, paper_id: str) -> Dict[str, Any]:
        """Save paper to research collection"""
        try:
            # Find paper
            paper = None
            for cached_papers in self.papers_cache.values():
                for p in cached_papers["data"].get("papers", []):
                    if p["id"] == paper_id:
                        paper = p
                        break
                if paper:
                    break
            
            if not paper:
                return {
                    "success": False,
                    "message": f"Paper {paper_id} not found"
                }
            
            # Add to saved papers
            if paper_id not in [p["id"] for p in self.saved_papers]:
                self.saved_papers.append(paper)
                
                return {
                    "success": True,
                    "message": f"Paper '{paper['title']}' saved to research collection"
                }
            else:
                return {
                    "success": False,
                    "message": "Paper already saved"
                }
        
        except Exception as e:
            logger.error(f"Error saving paper: {e}")
            return {
                "success": False,
                "message": f"Error saving paper: {str(e)}"
            }
    
    async def list_saved_papers(self) -> Dict[str, Any]:
        """List saved research papers"""
        return {
            "success": True,
            "papers": self.saved_papers,
            "count": len(self.saved_papers)
        }
    
    async def add_notes(self, paper_id: str, notes: str) -> Dict[str, Any]:
        """Add notes to a research paper"""
        try:
            self.research_notes[paper_id] = {
                "notes": notes,
                "timestamp": datetime.now().isoformat()
            }
            
            return {
                "success": True,
                "message": f"Notes added for paper {paper_id}"
            }
        
        except Exception as e:
            logger.error(f"Error adding notes: {e}")
            return {
                "success": False,
                "message": f"Error adding notes: {str(e)}"
            }
    
    async def get_status(self) -> Dict[str, Any]:
        """Get research module status"""
        return {
            "papers_cached": len(self.papers_cache),
            "papers_saved": len(self.saved_papers),
            "notes_count": len(self.research_notes),
            "research_topics": self.research_topics
        }
    
    async def execute_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific research action"""
        return await self.handle_command("research", {"action": [action]}, params)
    
    async def shutdown(self):
        """Shutdown research module"""
        logger.info("Research module shutdown complete")