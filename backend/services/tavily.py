import os
import requests
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

class TavilyService:
    def __init__(self):
        self.api_key = os.getenv("TAVILY_API_KEY")
        self.base_url = "https://api.tavily.com"
        
        if not self.api_key:
            raise ValueError("TAVILY_API_KEY not found in environment variables")
    
    def search(self, query: str, max_results: int = 5) -> List[Dict]:
        try:
            url = f"{self.base_url}/search"
            
            payload = {
                "api_key": self.api_key,
                "query": query,
                "search_depth": "basic",
                "include_answer": True,
                "include_images": False,
                "include_raw_content": False,
                "max_results": max_results
            }
            
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            data = response.json()
            
            results = []
            if "results" in data:
                for result in data["results"]:
                    results.append({
                        "title": result.get("title", ""),
                        "url": result.get("url", ""),
                        "content": result.get("content", ""),
                        "score": result.get("score", 0)
                    })
            
            return results
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error searching with Tavily: {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected error in Tavily search: {str(e)}")
    
