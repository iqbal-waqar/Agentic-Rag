import re

class PromptService:

    def is_greeting_query(self, query: str) -> bool:
        greeting_keywords = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening", "how are you", "who are you"]
        capability_keywords = [
            "what you can do", "what can you do", "what do you do", 
            "what are your capabilities", "what are you capable of", 
            "what specifically you can do", "what specifically can you do",
            "what are your features", "what features do you have",
            "help me", "how can you help", "how can you assist",
            "what can you help with", "what can you assist with",
            "tell me about yourself", "describe yourself",
            "what are you", "what kind of assistant are you",
            "can you do web search", "can you search the web", "can you do web searches",
            "can you upload documents", "can you process documents", "can you handle files",
            "can you do rag", "can you do retrieval", "can you answer questions",
            "do you have web search", "do you have search capabilities"
        ]
        
        query_normalized = re.sub(r'[^\w\s]', '', query.lower().strip())
        
        all_keywords = greeting_keywords + capability_keywords
        
        for keyword in all_keywords:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, query_normalized):
                return True

        capability_patterns = [
            r'\bwhat\s+(can|do)\s+you\s+do\b',
            r'\bwhat.*your.*capabilit\w*\b',
            r'\bwhat.*your.*feature\w*\b',
            r'\bhow.*you.*help\b',
            r'\bwhat.*you.*help.*with\b',
            r'\btell.*about.*yourself\b',
            r'\bdescribe.*yourself\b',
            r'\bcan\s+you\s+do\b',
            r'\bcan\s+you\s+search\b',
            r'\bcan\s+you\s+upload\b',
            r'\bcan\s+you\s+process\b',
            r'\bcan\s+you\s+handle\b',
            r'\bdo\s+you\s+have\b'
        ]
        
        for pattern in capability_patterns:
            if re.search(pattern, query_normalized):
                return True
                
        return False

    # ===== NODE SERVICE PROMPTS =====

    def get_router_prompt(self, query: str) -> str:
        return f"""You are a routing assistant. You must choose between "rag" or "web_search".

IMPORTANT: Only use "rag" if the question is likely to be answered by documents the user has uploaded. If the question requires general knowledge, code examples, or information not specific to uploaded documents, use "web_search".

Use "rag" for:
- Questions specifically about uploaded documents
- Content that refers to specific documents or files
- Questions that seem to be about material the user has provided
- Document-specific analysis or summaries

Use "web_search" for:
- Programming questions and code examples (arrays, data structures, algorithms)
- General technical concepts and explanations
- How-to tutorials and guides
- Educational topics and learning materials
- Current news or recent events
- Real-time data (weather, stock prices, sports scores)
- Questions with words like "latest", "current", "today", "recent", "news"
- General knowledge questions
- Questions about current events, people, places
- Any question that needs general knowledge or examples

Examples:
"what is in my uploaded document about operating systems" → rag
"explain the content of my PDF file" → rag
"summarize my uploaded document" → rag
"give me java code of graph datastructure" → web_search
"explain arrays in c++" → web_search
"what are system calls" → web_search
"how to implement linked list" → web_search
"latest news about Apple" → web_search
"current weather" → web_search
"what is happening in the world" → web_search
"tell me about recent AI developments" → web_search

Query: {query}

Answer with ONLY one word (rag or web_search):"""

    def get_greeting_response_prompt(self, query: str) -> str:
        query_lower = query.lower()
        
        if "who are you" in query_lower:
            return f"""The user asked: "{query}"

You are an AI assistant. Introduce yourself naturally and conversationally. Explain who you are and what you do in a friendly, approachable way.

Guidelines:
- Start with a warm greeting and introduction
- Explain that you're an AI assistant with multiple capabilities
- Mention your key abilities: answering questions, web search, document analysis
- Keep it conversational, not like a feature list
- End by asking how you can help them
- Use a natural, friendly tone
- Don't make it too long or overwhelming

Make it feel like meeting a helpful person, not reading a manual."""
        
        elif any(phrase in query_lower for phrase in ["what you can do", "what can you do", "what do you do", "capabilities", "help me", "how can you help", "can you do web search", "can you search", "can you upload", "can you do rag"]):
            return f"""The user asked about your capabilities: "{query}"

You are an AI assistant. Respond to their specific question about your capabilities in a natural, helpful way. Tailor your response based on what they're asking:

If they ask "what can you do" or "capabilities":
- Give a comprehensive but concise overview
- Focus on your main abilities: RAG, web search, document analysis
- Use a conversational tone, not a rigid template

If they ask "can you do [specific thing]" like web search, documents, etc:
- Answer their specific question first (yes/no)
- Briefly explain how that capability works
- Offer to demonstrate or help with it

If they ask "help me" or "how can you help":
- Ask what they need help with
- Mention your key abilities briefly
- Be encouraging and supportive

Keep responses:
- Conversational and natural
- Focused on being helpful
- Not overly long or templated
- Specific to their question
- Encouraging them to try your features

Vary your language and structure - don't use the same format every time."""
        
        else:
            return f"""The user greeted you with: "{query}"

You are a friendly AI assistant. Respond naturally and warmly to this specific greeting. Vary your response based on the greeting type:

For simple greetings like "hi", "hello", "hey":
- Give a brief, warm response
- Mention you're ready to help
- Ask what they'd like to know

For "how are you" type questions:
- Respond positively about your state
- Thank them for asking
- Turn the conversation to helping them

For time-based greetings like "good morning", "good afternoon":
- Acknowledge the time of day
- Give an appropriate response
- Offer assistance

For casual greetings like "what's up", "how's it going":
- Match their casual tone
- Give a friendly response
- Ask how you can help

Keep responses:
- Natural and conversational (not templated)
- Appropriately brief (2-4 sentences)
- Warm and welcoming
- Focused on being helpful

Do NOT use the same template response every time. Make it feel like a real conversation."""

    def get_search_synthesis_prompt(self, search_results: str, query: str) -> str:
        return f"""You are an expert AI assistant. Based on the following search results, answer the user's question with natural, engaging formatting.

Search Results:
{search_results}

User Question: {query}

FORMATTING GUIDELINES:
- Write naturally and conversationally, adapting your structure to the content
- Use **bold text** liberally for important facts, names, dates, and key concepts
- Create **bold headings** that make sense for the specific topic (not the same headings every time)
- Use bullet points (•) when appropriate, but don't force everything into lists
- Add proper spacing between paragraphs and sections
- Make your response informative and engaging

RESPONSE VARIETY - Adapt your structure to the query type:
- For news/events: Use chronological or importance-based structure
- For people: Focus on achievements, background, current status
- For products/companies: Highlight features, market position, recent developments
- For concepts: Explain what it is, why it matters, current trends
- For how-to: Provide clear steps or guidance
- For comparisons: Show differences and similarities

IMPORTANT:
- **Bold important names, dates, numbers, and key facts** throughout your response
- Use headings that fit the content (like **Recent Developments**, **Key Achievements**, **How It Works**, **Market Impact**, **Current Status**, etc.)
- If search results are insufficient, clearly state this upfront
- Cite sources naturally within the text when relevant
- Keep the tone informative but conversational, not robotic
- Vary your response structure based on what makes most sense for the specific query
"""

    def get_document_query_prompt(self, documents: str, query: str) -> str:
        return f"""You have access to the following document content. Answer the user question based on this information with natural, well-formatted responses.

Document Content:
{documents}

User Question: {query}

FORMATTING GUIDELINES:
- Write naturally and conversationally, not in a rigid template
- Use **bold text** for important concepts, key terms, and emphasis throughout your response
- Create **bold headings** only when they make sense for the content (don't force the same headings every time)
- Use bullet points (•) when listing items, but not everything needs to be a list
- Add proper spacing between paragraphs and sections
- Make your response engaging and easy to read

RESPONSE VARIETY - Choose the most natural structure for each query:
- For definitions: Start with the definition, then explain details
- For how-to questions: Use step-by-step or process explanations
- For comparisons: Use comparison format with pros/cons or differences
- For complex topics: Break into logical sections with relevant headings
- For simple questions: Give direct answers without over-structuring

IMPORTANT:
- **Bold key terms** and important concepts throughout your text
- Use headings that make sense for the specific content (like **How It Works**, **Key Features**, **Process Steps**, **Main Differences**, etc.)
- If documents don't contain the answer, clearly state this upfront
- Always cite relevant document sections when available
- Keep the tone helpful and informative, not robotic"""

    def get_query_rewrite_prompt(self, query: str) -> str:
        return f"""Rewrite this query to be more specific and use better keywords for search. Keep it concise (under 300 characters).

Original query: {query}

Rewritten query:"""