import httpx
from typing import Dict, Any, List, Optional
import json

class ShopifyClient:
    def __init__(self, shop_domain: str, access_token: str):
        self.shop_domain = shop_domain.rstrip('/')
        if not self.shop_domain.startswith('http'):
            self.shop_domain = f"https://{self.shop_domain}"
        self.access_token = access_token
        self.base_url = f"{self.shop_domain}/admin/api/2024-01"
        self.headers = {
            "X-Shopify-Access-Token": access_token,
            "Content-Type": "application/json"
        }
    
    async def get_orders(self, limit: int = 250, created_at_min: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetch orders from Shopify"""
        url = f"{self.base_url}/orders.json"
        params = {"limit": limit}
        if created_at_min:
            params["created_at_min"] = created_at_min
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("orders", [])
    
    async def get_products(self, limit: int = 250) -> List[Dict[str, Any]]:
        """Fetch products from Shopify"""
        url = f"{self.base_url}/products.json"
        params = {"limit": limit}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("products", [])
    
    async def get_inventory_levels(self, location_ids: Optional[List[int]] = None) -> List[Dict[str, Any]]:
        """Fetch inventory levels from Shopify"""
        url = f"{self.base_url}/inventory_levels.json"
        params = {}
        if location_ids:
            params["location_ids"] = ",".join(map(str, location_ids))
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("inventory_levels", [])
    
    async def get_customers(self, limit: int = 250) -> List[Dict[str, Any]]:
        """Fetch customers from Shopify"""
        url = f"{self.base_url}/customers.json"
        params = {"limit": limit}
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("customers", [])
    
    async def execute_shopifyql(self, query: str) -> Dict[str, Any]:
        """Execute ShopifyQL query via GraphQL Admin API"""
        # ShopifyQL is executed via GraphQL Admin API
        graphql_url = f"{self.shop_domain}/admin/api/2024-01/graphql.json"
        
        graphql_query = """
        mutation {
            bulkOperationRunQuery(query: $query) {
                bulkOperation {
                    id
                    status
                }
                userErrors {
                    field
                    message
                }
            }
        }
        """
        
        # For simplicity, we'll use REST API as fallback
        # In production, implement proper GraphQL ShopifyQL execution
        return await self.get_data_fallback(query)
    
    async def get_data_fallback(self, query: str) -> Dict[str, Any]:
        """Fallback method to get data using REST API when ShopifyQL is not available"""
        query_lower = query.lower()
        
        if "orders" in query_lower:
            orders = await self.get_orders()
            return {"data": orders, "type": "orders", "count": len(orders)}
        elif "products" in query_lower:
            products = await self.get_products()
            return {"data": products, "type": "products", "count": len(products)}
        elif "inventory" in query_lower:
            inventory = await self.get_inventory_levels()
            return {"data": inventory, "type": "inventory", "count": len(inventory)}
        elif "customers" in query_lower:
            customers = await self.get_customers()
            return {"data": customers, "type": "customers", "count": len(customers)}
        else:
            # Default to orders
            orders = await self.get_orders()
            return {"data": orders, "type": "orders", "count": len(orders)}

