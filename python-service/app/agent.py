import json
import re
import asyncio
from typing import Dict, Any, Optional
from openai import OpenAI
from app.shopify_client import ShopifyClient
import os

class AnalyticsAgent:
    def __init__(self, shopify_client: ShopifyClient):
        self.shopify_client = shopify_client
        self.llm_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))
        self.model = os.getenv("LLM_MODEL", "gpt-4")
    
    async def process_question(self, question: str) -> Dict[str, Any]:
        """
        Main agentic workflow:
        1. Understand intent
        2. Plan data requirements
        3. Generate ShopifyQL
        4. Execute query
        5. Explain results
        """
        try:
            # Step 1: Understand intent and classify
            intent = await self._classify_intent(question)
            
            # Step 2: Plan what data is needed
            data_requirements = await self._plan_data_requirements(question, intent)
            
            # Step 3: Generate ShopifyQL query
            shopifyql_query = await self._generate_shopifyql(question, intent, data_requirements)
            
            # Step 4: Execute query
            query_result = await self._execute_query(shopifyql_query)
            
            # Step 5: Explain results in simple language
            explanation = await self._explain_results(question, query_result, intent)
            
            # Determine confidence
            confidence = self._calculate_confidence(query_result, shopifyql_query)
            
            return {
                "answer": explanation,
                "confidence": confidence,
                "query_used": shopifyql_query
            }
        except Exception as e:
            return {
                "answer": f"I encountered an error processing your question: {str(e)}. Please try rephrasing your question.",
                "confidence": "low",
                "query_used": None
            }
    
    async def _classify_intent(self, question: str) -> Dict[str, Any]:
        """Classify the user's intent using LLM"""
        prompt = f"""Analyze this question about Shopify store data and classify the intent.

Question: "{question}"

Return a JSON object with:
- intent_type: one of ["inventory", "sales", "customers", "products", "mixed"]
- time_period: extract time period if mentioned (e.g., "last 30 days", "next week", "last month")
- metrics: list of metrics mentioned (e.g., ["units", "revenue", "orders"])
- product_mentioned: product name if mentioned, null otherwise

Example response:
{{"intent_type": "inventory", "time_period": "next month", "metrics": ["units"], "product_mentioned": "Product X"}}

Response (JSON only):"""

        # Run LLM call in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.llm_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a data analyst assistant. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
        )
        
        result_text = response.choices[0].message.content.strip()
        # Extract JSON from response
        json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return {"intent_type": "mixed", "time_period": None, "metrics": [], "product_mentioned": None}
    
    async def _plan_data_requirements(self, question: str, intent: Dict[str, Any]) -> Dict[str, Any]:
        """Plan what Shopify data tables and fields are needed"""
        prompt = f"""Based on this question and intent, determine what Shopify data is needed.

Question: "{question}"
Intent: {json.dumps(intent)}

Return JSON with:
- tables: list of Shopify tables needed (e.g., ["orders", "products", "inventory_levels"])
- fields: list of specific fields needed
- aggregations: what aggregations are needed (e.g., "sum", "count", "average")
- filters: what filters to apply

Response (JSON only):"""

        import asyncio
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.llm_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a Shopify data expert. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
        )
        
        result_text = response.choices[0].message.content.strip()
        json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return {"tables": ["orders"], "fields": [], "aggregations": [], "filters": []}
    
    async def _generate_shopifyql(self, question: str, intent: Dict[str, Any], data_requirements: Dict[str, Any]) -> str:
        """Generate ShopifyQL query using LLM"""
        prompt = f"""Generate a ShopifyQL query to answer this question.

Question: "{question}"
Intent: {json.dumps(intent)}
Data Requirements: {json.dumps(data_requirements)}

ShopifyQL syntax examples:
- FROM orders SELECT COUNT(*) WHERE created_at > '2024-01-01'
- FROM products SELECT title, inventory_quantity WHERE inventory_quantity < 10
- FROM orders SELECT SUM(total_price) WHERE created_at >= '2024-01-01' GROUP BY product_title

Important:
- Use proper ShopifyQL syntax
- Include date filters based on time_period in intent
- Use appropriate aggregations
- Return ONLY the ShopifyQL query, no explanations

ShopifyQL Query:"""

        import asyncio
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.llm_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a ShopifyQL expert. Return only the query, no markdown, no code blocks."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )
        )
        
        query = response.choices[0].message.content.strip()
        # Clean up if wrapped in code blocks
        query = re.sub(r'```(?:shopifyql|sql)?\s*\n?', '', query)
        query = query.strip().strip('`')
        return query
    
    async def _execute_query(self, shopifyql_query: str) -> Dict[str, Any]:
        """Execute ShopifyQL query via Shopify API"""
        try:
            # For now, we'll use Shopify REST API as fallback
            # ShopifyQL requires GraphQL Admin API
            # This is a simplified version - in production, use proper ShopifyQL endpoint
            
            # Check if query is simple enough for REST API
            if "FROM orders" in shopifyql_query.upper():
                return await self._execute_orders_query(shopifyql_query)
            elif "FROM products" in shopifyql_query.upper():
                return await self._execute_products_query(shopifyql_query)
            else:
                # Fallback: use REST API to get relevant data
                return await self.shopify_client.get_data_fallback(shopifyql_query)
        except Exception as e:
            raise Exception(f"Query execution failed: {str(e)}")
    
    async def _execute_orders_query(self, query: str) -> Dict[str, Any]:
        """Execute orders-related query using REST API"""
        # Parse query to extract filters
        # This is simplified - in production, use proper ShopifyQL execution
        orders = await self.shopify_client.get_orders()
        return {"data": orders, "type": "orders"}
    
    async def _execute_products_query(self, query: str) -> Dict[str, Any]:
        """Execute products-related query using REST API"""
        products = await self.shopify_client.get_products()
        return {"data": products, "type": "products"}
    
    async def _explain_results(self, question: str, query_result: Dict[str, Any], intent: Dict[str, Any]) -> str:
        """Convert technical results into simple, business-friendly language"""
        prompt = f"""Convert this Shopify data analysis result into a simple, clear answer for a business owner.

Original Question: "{question}"
Intent: {json.dumps(intent)}
Query Result: {json.dumps(query_result, default=str)}

Requirements:
- Use simple, layman-friendly language
- Avoid technical jargon
- Provide actionable insights
- If numbers are involved, make them easy to understand
- If the result is empty or unclear, explain why and suggest alternatives

Answer (2-3 sentences max):"""

        import asyncio
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: self.llm_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a business analyst who explains data insights in simple terms."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
        )
        
        return response.choices[0].message.content.strip()
    
    def _calculate_confidence(self, query_result: Dict[str, Any], query: str) -> str:
        """Calculate confidence level based on result quality"""
        if not query_result or not query_result.get("data"):
            return "low"
        
        data = query_result.get("data", [])
        if isinstance(data, list) and len(data) == 0:
            return "low"
        
        if query and len(query) > 20:
            return "high"
        
        return "medium"

