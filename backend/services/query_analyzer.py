class QueryAnalyzerService:

    def __init__(self):
        self.programming_indicators = ['code', 'implementation', 'example', 'syntax', 'program', 'function', 'method', 'class', 'algorithm']
        self.programming_languages = ['java', 'python', 'c++', 'javascript', 'c#', 'php', 'ruby', 'go', 'rust', 'swift']
        self.data_structures = ['array', 'list', 'stack', 'queue', 'tree', 'graph', 'hash', 'map', 'set', 'linked']
        self.common_words = {'what', 'is', 'how', 'to', 'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'for', 'with', 'by', 'from', 'about', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'up', 'down', 'out', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'give', 'me', 'show', 'explain', 'tell', 'code', 'example', 'of'}
        self.code_patterns = ['{', '}', '()', '[]', 'class ', 'function ', 'def ', 'public ', 'private ', 'int ', 'string ', 'void ', '#include', 'import ', 'package ']
    
    def is_programming_query(self, query: str) -> bool:
        query_lower = query.lower()
        return (any(indicator in query_lower for indicator in self.programming_indicators) or 
                any(lang in query_lower for lang in self.programming_languages) or 
                any(ds in query_lower for ds in self.data_structures))
    
    def is_code_request(self, query: str) -> bool:
        query_lower = query.lower()
        return (self.is_programming_query(query) and 
                any(word in query_lower for word in ['code', 'example', 'implementation', 'syntax', 'how to']))
    
    def extract_query_words(self, query: str) -> list:
        query_lower = query.lower()
        return [word.strip('.,!?;:()[]{}') for word in query_lower.split() 
                if len(word) > 2 and word not in self.common_words]
    
    def content_has_code(self, content: str) -> bool:
        content_lower = content.lower()
        return any(pattern in content_lower for pattern in self.code_patterns)
    
    def check_content_relevance(self, query: str, content: str) -> bool:
        query_lower = query.lower()
        content_lower = content.lower()
        
        query_words = self.extract_query_words(query)
        is_programming_query = self.is_programming_query(query)
        
        if is_programming_query:
            has_code = self.content_has_code(content)
            if not has_code:
                return False
        
        matches = sum(1 for word in query_words if word in content_lower)
        match_ratio = matches / len(query_words) if query_words else 0
        
        if is_programming_query:
            return match_ratio >= 0.3
        else:
            return match_ratio >= 0.2