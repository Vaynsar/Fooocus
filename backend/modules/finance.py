"""
Finance Module
Handles financial management, portfolio tracking, and investment analysis
"""

import asyncio
import logging
import aiohttp
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class FinanceModule:
    """Financial management and investment tracking module"""
    
    def __init__(self):
        self.portfolio = {}
        self.transactions = []
        self.budgets = {}
        self.investments = {}
        self.market_data = {}
        
    async def initialize(self):
        """Initialize finance module"""
        try:
            # Load financial data
            await self._load_financial_data()
            
            # Initialize market data
            await self._load_market_data()
            
            logger.info("✅ Finance module initialized")
        
        except Exception as e:
            logger.error(f"❌ Failed to initialize Finance module: {e}")
    
    async def _load_financial_data(self):
        """Load financial data from storage"""
        # This would load from database or files
        self.portfolio = {
            "total_value": 50000.0,
            "cash": 10000.0,
            "investments": 40000.0,
            "currency": "USD"
        }
        
        self.budgets = {
            "monthly": {
                "income": 5000.0,
                "expenses": 3500.0,
                "savings": 1500.0
            },
            "categories": {
                "housing": 1500.0,
                "food": 600.0,
                "transportation": 400.0,
                "entertainment": 300.0,
                "utilities": 200.0,
                "other": 500.0
            }
        }
        
        self.investments = {
            "AAPL": {"shares": 10, "avg_price": 150.0, "current_price": 175.0},
            "GOOGL": {"shares": 5, "avg_price": 2500.0, "current_price": 2800.0},
            "TSLA": {"shares": 20, "avg_price": 200.0, "current_price": 180.0}
        }
    
    async def _load_market_data(self):
        """Load current market data"""
        try:
            # This would fetch from real market APIs
            # For now, we'll use mock data
            self.market_data = {
                "AAPL": {"price": 175.0, "change": 2.5, "change_percent": 1.45},
                "GOOGL": {"price": 2800.0, "change": -15.0, "change_percent": -0.53},
                "TSLA": {"price": 180.0, "change": -5.0, "change_percent": -2.70}
            }
        except Exception as e:
            logger.error(f"Error loading market data: {e}")
    
    async def handle_command(self, intent: str, entities: Dict[str, List[str]], params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle finance commands"""
        try:
            if intent == "finance" or "finance" in str(entities):
                action = entities.get("action", ["status"])[0].lower()
                
                if action in ["status", "check"]:
                    return await self.get_financial_status()
                elif action in ["portfolio", "investments"]:
                    return await self.get_portfolio()
                elif action in ["budget", "budgets"]:
                    return await self.get_budget_status()
                elif action in ["transaction", "transactions"]:
                    return await self.handle_transaction_command(params)
                elif action in ["market", "stocks"]:
                    return await self.get_market_data()
                elif action in ["analyze", "analysis"]:
                    return await self.analyze_portfolio()
                elif action in ["goal", "goals"]:
                    return await self.handle_goals_command(params)
                else:
                    return {
                        "success": False,
                        "message": f"Unknown finance action: {action}"
                    }
            
            return {
                "success": False,
                "message": "Not a finance command"
            }
        
        except Exception as e:
            logger.error(f"Error handling finance command: {e}")
            return {
                "success": False,
                "message": f"Error handling finance command: {str(e)}"
            }
    
    async def get_financial_status(self) -> Dict[str, Any]:
        """Get overall financial status"""
        total_investment_value = sum(
            investment["shares"] * self.market_data.get(symbol, {}).get("price", investment["avg_price"])
            for symbol, investment in self.investments.items()
        )
        
        total_gain_loss = sum(
            investment["shares"] * (self.market_data.get(symbol, {}).get("price", investment["avg_price"]) - investment["avg_price"])
            for symbol, investment in self.investments.items()
        )
        
        return {
            "success": True,
            "portfolio": {
                "total_value": self.portfolio["total_value"],
                "cash": self.portfolio["cash"],
                "investments_value": total_investment_value,
                "total_gain_loss": total_gain_loss,
                "total_gain_loss_percent": (total_gain_loss / (total_investment_value - total_gain_loss)) * 100 if total_investment_value > 0 else 0
            },
            "budget": self.budgets,
            "recent_transactions": self.transactions[-5:],  # Last 5 transactions
            "market_summary": self._get_market_summary()
        }
    
    async def get_portfolio(self) -> Dict[str, Any]:
        """Get detailed portfolio information"""
        portfolio_details = []
        
        for symbol, investment in self.investments.items():
            current_price = self.market_data.get(symbol, {}).get("price", investment["avg_price"])
            current_value = investment["shares"] * current_price
            gain_loss = current_value - (investment["shares"] * investment["avg_price"])
            gain_loss_percent = (gain_loss / (investment["shares"] * investment["avg_price"])) * 100
            
            portfolio_details.append({
                "symbol": symbol,
                "shares": investment["shares"],
                "avg_price": investment["avg_price"],
                "current_price": current_price,
                "current_value": current_value,
                "gain_loss": gain_loss,
                "gain_loss_percent": gain_loss_percent
            })
        
        return {
            "success": True,
            "portfolio": portfolio_details,
            "total_value": sum(item["current_value"] for item in portfolio_details)
        }
    
    async def get_budget_status(self) -> Dict[str, Any]:
        """Get budget status and spending analysis"""
        monthly_budget = self.budgets["monthly"]
        categories = self.budgets["categories"]
        
        # Calculate spending percentages
        total_expenses = sum(categories.values())
        spending_analysis = {}
        
        for category, amount in categories.items():
            percentage = (amount / total_expenses) * 100 if total_expenses > 0 else 0
            spending_analysis[category] = {
                "amount": amount,
                "percentage": percentage,
                "remaining": monthly_budget["income"] - total_expenses
            }
        
        return {
            "success": True,
            "monthly_budget": monthly_budget,
            "category_breakdown": spending_analysis,
            "savings_rate": (monthly_budget["savings"] / monthly_budget["income"]) * 100
        }
    
    async def handle_transaction_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle transaction-related commands"""
        action = params.get("action", "list")
        
        if action == "add":
            transaction = {
                "id": f"txn_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "type": params.get("type", "expense"),  # income, expense, transfer
                "amount": params.get("amount", 0.0),
                "category": params.get("category", "other"),
                "description": params.get("description", ""),
                "date": params.get("date", datetime.now().isoformat()),
                "account": params.get("account", "checking")
            }
            
            self.transactions.append(transaction)
            
            # Update budget if expense
            if transaction["type"] == "expense":
                category = transaction["category"]
                if category in self.budgets["categories"]:
                    self.budgets["categories"][category] += transaction["amount"]
            
            return {
                "success": True,
                "message": f"Transaction added: {transaction['type']} of ${transaction['amount']}"
            }
        
        elif action == "list":
            return {
                "success": True,
                "transactions": self.transactions[-20:]  # Last 20 transactions
            }
        
        else:
            return {
                "success": False,
                "message": f"Unknown transaction action: {action}"
            }
    
    async def get_market_data(self) -> Dict[str, Any]:
        """Get current market data"""
        return {
            "success": True,
            "market_data": self.market_data,
            "last_updated": datetime.now().isoformat()
        }
    
    async def analyze_portfolio(self) -> Dict[str, Any]:
        """Analyze portfolio performance and provide insights"""
        analysis = {
            "performance": self._analyze_performance(),
            "diversification": self._analyze_diversification(),
            "risk_assessment": self._assess_risk(),
            "recommendations": self._generate_recommendations()
        }
        
        return {
            "success": True,
            "analysis": analysis
        }
    
    def _analyze_performance(self) -> Dict[str, Any]:
        """Analyze portfolio performance"""
        total_gain_loss = 0
        total_invested = 0
        
        for symbol, investment in self.investments.items():
            current_price = self.market_data.get(symbol, {}).get("price", investment["avg_price"])
            invested_value = investment["shares"] * investment["avg_price"]
            current_value = investment["shares"] * current_price
            
            total_invested += invested_value
            total_gain_loss += (current_value - invested_value)
        
        return {
            "total_gain_loss": total_gain_loss,
            "total_gain_loss_percent": (total_gain_loss / total_invested) * 100 if total_invested > 0 else 0,
            "best_performer": self._get_best_performer(),
            "worst_performer": self._get_worst_performer()
        }
    
    def _analyze_diversification(self) -> Dict[str, Any]:
        """Analyze portfolio diversification"""
        # Simple diversification analysis
        total_value = sum(
            investment["shares"] * self.market_data.get(symbol, {}).get("price", investment["avg_price"])
            for symbol, investment in self.investments.items()
        )
        
        diversification = {}
        for symbol, investment in self.investments.items():
            current_value = investment["shares"] * self.market_data.get(symbol, {}).get("price", investment["avg_price"])
            diversification[symbol] = (current_value / total_value) * 100 if total_value > 0 else 0
        
        return {
            "holdings": diversification,
            "concentration_risk": max(diversification.values()) if diversification else 0,
            "diversification_score": self._calculate_diversification_score(diversification)
        }
    
    def _assess_risk(self) -> Dict[str, Any]:
        """Assess portfolio risk"""
        # Simple risk assessment based on volatility
        risk_level = "medium"  # Would calculate based on actual volatility
        
        return {
            "risk_level": risk_level,
            "volatility": "moderate",
            "risk_factors": ["market volatility", "concentration risk"]
        }
    
    def _generate_recommendations(self) -> List[str]:
        """Generate investment recommendations"""
        recommendations = []
        
        # Check for over-concentration
        diversification = self._analyze_diversification()
        if diversification["concentration_risk"] > 50:
            recommendations.append("Consider diversifying your portfolio to reduce concentration risk")
        
        # Check for underperformance
        performance = self._analyze_performance()
        if performance["total_gain_loss_percent"] < -10:
            recommendations.append("Consider reviewing your investment strategy due to recent losses")
        
        # Check for cash allocation
        cash_percentage = (self.portfolio["cash"] / self.portfolio["total_value"]) * 100
        if cash_percentage > 30:
            recommendations.append("Consider investing excess cash for better returns")
        elif cash_percentage < 5:
            recommendations.append("Consider maintaining more cash for emergencies")
        
        return recommendations
    
    def _get_best_performer(self) -> str:
        """Get best performing stock"""
        best_symbol = None
        best_performance = -float('inf')
        
        for symbol, investment in self.investments.items():
            current_price = self.market_data.get(symbol, {}).get("price", investment["avg_price"])
            performance = ((current_price - investment["avg_price"]) / investment["avg_price"]) * 100
            
            if performance > best_performance:
                best_performance = performance
                best_symbol = symbol
        
        return best_symbol or "None"
    
    def _get_worst_performer(self) -> str:
        """Get worst performing stock"""
        worst_symbol = None
        worst_performance = float('inf')
        
        for symbol, investment in self.investments.items():
            current_price = self.market_data.get(symbol, {}).get("price", investment["avg_price"])
            performance = ((current_price - investment["avg_price"]) / investment["avg_price"]) * 100
            
            if performance < worst_performance:
                worst_performance = performance
                worst_symbol = symbol
        
        return worst_symbol or "None"
    
    def _calculate_diversification_score(self, diversification: Dict[str, float]) -> float:
        """Calculate diversification score (0-100)"""
        if not diversification:
            return 0
        
        # Calculate Herfindahl index (lower is better)
        herfindahl = sum(weight ** 2 for weight in diversification.values())
        
        # Convert to score (0-100, higher is better)
        max_herfindahl = 1.0  # Maximum possible value
        score = (1 - herfindahl) * 100
        
        return max(0, min(100, score))
    
    def _get_market_summary(self) -> Dict[str, Any]:
        """Get market summary"""
        total_change = sum(
            self.market_data.get(symbol, {}).get("change", 0)
            for symbol in self.investments.keys()
        )
        
        return {
            "total_change": total_change,
            "market_trend": "up" if total_change > 0 else "down" if total_change < 0 else "flat",
            "active_stocks": len(self.investments)
        }
    
    async def handle_goals_command(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle financial goals"""
        # This would handle setting and tracking financial goals
        return {
            "success": True,
            "message": "Financial goals feature coming soon"
        }
    
    async def get_status(self) -> Dict[str, Any]:
        """Get finance module status"""
        return {
            "portfolio_value": self.portfolio["total_value"],
            "investments_count": len(self.investments),
            "transactions_count": len(self.transactions),
            "budget_categories": len(self.budgets["categories"]),
            "market_data_updated": datetime.now().isoformat()
        }
    
    async def execute_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific finance action"""
        return await self.handle_command("finance", {"action": [action]}, params)
    
    async def shutdown(self):
        """Shutdown finance module"""
        logger.info("Finance module shutdown complete")