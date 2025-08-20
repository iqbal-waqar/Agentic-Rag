import re

class ResponseFormatterService:

    def format_response(self, content: str) -> str:

        content = content.strip()

        content = self._fix_headings(content)
        content = self._fix_bullet_points(content)
        content = self._fix_spacing(content)
        content = self._enhance_bold_formatting(content)
        content = self._clean_up_formatting(content)
        content = self._add_friendly_closing(content)
        
        return content.strip()
    
    def _fix_headings(self, content: str) -> str:
        heading_keywords = [
            'brief answer summary', 'key information', 'details', 'summary', 
            'conclusion', 'key findings', 'overview', 'introduction', 
            'background', 'main points', 'important notes', 'additional information',
            'recent developments', 'key achievements', 'how it works', 'market impact', 
            'current status', 'key features', 'process steps', 'main differences',
            'what is', 'why it matters', 'current trends', 'latest news', 'breaking news',
            'recent updates', 'key points', 'important facts', 'notable features',
            'recent changes', 'major updates', 'key benefits', 'main advantages'
        ]
        
        for keyword in heading_keywords:
            pattern = rf'(?i)^{re.escape(keyword)}(?:\s*[:\-]?\s*)'
            replacement = f'**{keyword.title()}**\n\n'
            content = re.sub(pattern, replacement, content, flags=re.MULTILINE)
            
            pattern = rf'(?i)(?:^|\n)\*\s*{re.escape(keyword)}(?:\s*[:\-]?\s*)'
            replacement = f'\n**{keyword.title()}**\n\n'
            content = re.sub(pattern, replacement, content, flags=re.MULTILINE)
        
        return content
    
    def _fix_bullet_points(self, content: str) -> str:
        content = re.sub(r'\n\s*\*\s+([^*\n])', r'\n\n• \1', content)
        content = re.sub(r'\n\s*[-]\s+', r'\n\n• ', content)
        return content
    
    def _fix_spacing(self, content: str) -> str:
        content = re.sub(r'(\*\*[^*]+\*\*)\n([^\n•])', r'\1\n\n\2', content)
        
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        content = re.sub(r'([^\n])\n(• )', r'\1\n\n\2', content)
        
        content = re.sub(r'(\*\*[^*]+\*\*)\n([^•\n\s])', r'\1\n\n\2', content)
        
        return content
    
    def _enhance_bold_formatting(self, content: str) -> str:
        technical_patterns = [
            (r'(?<!\*)\b(API|HTTP|HTTPS|JSON|XML|SQL|NoSQL|REST|GraphQL|OAuth|JWT)\b(?!\*)', r'**\1**'),
            (r'(?<!\*)\b(Python|JavaScript|Java|React|Node\.js|Django|Flask)\b(?!\*)', r'**\1**'),
            (r'(?<!\*)\b(AWS|Azure|Docker|Kubernetes|Git|GitHub)\b(?!\*)', r'**\1**'),
            (r'(?<!\*)\b(AI|ML|Machine Learning|Deep Learning|Neural Network)\b(?!\*)', r'**\1**'),
            (r'(?<!\*)\b(CPU|GPU|RAM|SSD|HDD|OS|Operating System)\b(?!\*)', r'**\1**')
        ]
        
        for pattern, replacement in technical_patterns:
            content = re.sub(pattern, replacement, content, flags=re.IGNORECASE)
        
        content = re.sub(r'(?<!\*)\b(\d+(?:\.\d+)?)\s*(GB|MB|KB|TB|GHz|MHz|%|percent)\b(?!\*)', r'**\1 \2**', content, flags=re.IGNORECASE)
        
        content = re.sub(r'(?<!\*)\b(20[0-2][0-9]|19[5-9][0-9])\b(?!\*)', r'**\1**', content)
        
        return content
    
    def _clean_up_formatting(self, content: str) -> str:
        content = re.sub(r' +', ' ', content)
        return content
    
    def _add_friendly_closing(self, content: str) -> str:
        if not re.search(r'(thank you|let me know if|how else can i help|for more information|another question)', content, re.IGNORECASE):
            content += "\n\n---\n\n*Let me know if you need more details or have another question!*"
        return content