"""
VAYNSAR Finance Module
Handles financial tracking, budgeting, and investment monitoring
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class FinanceModule:
    """Financial management and tracking system"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.is_initialized = False
        self.accounts = {}
        self.budget_categories = {
            "housing": {"budget": 2000, "spent": 0},
            "food": {"budget": 600, "spent": 0},
            "transportation": {"budget": 400, "spent": 0},
            "utilities": {"budget": 300, "spent": 0},
            "entertainment": {"budget": 200, "spent": 0},
            "healthcare": {"budget": 200, "spent": 0},
            "savings": {"budget": 1000, "spent": 0}
        }
    
    async def initialize(self):
        """Initialize finance module"""
        try:
            logger.info("💰 Initializing Finance Module...")
            
            # Load financial settings
            if self.db_manager:
                settings = await self.db_manager.get_system_settings()
                budget_settings = settings.get("budget_categories", {})
                self.budget_categories.update(budget_settings)
            
            # Setup mock accounts
            await self._setup_mock_accounts()
            
            self.is_initialized = True
            logger.info("✅ Finance Module ready!")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize Finance Module: {e}")
            self.is_initialized = True
    
    async def _setup_mock_accounts(self):
        """Setup mock financial accounts"""
        mock_accounts = {
            "checking": {
                "name": "Primary Checking",
                "type": "checking",
                "balance": 5420.50,
                "currency": "USD"
            },
            "savings": {
                "name": "High-Yield Savings",
                "type": "savings", 
                "balance": 25000.00,
                "currency": "USD"
            },
            "investment": {
                "name": "Investment Portfolio",
                "type": "investment",
                "balance": 45000.00,
                "currency": "USD"
            },
            "credit": {
                "name": "Credit Card",
                "type": "credit",
                "balance": -1250.75,  # Negative for debt
                "currency": "USD"
            }
        }
        
        self.accounts = mock_accounts
        logger.info(f"✅ Setup {len(mock_accounts)} financial accounts")
    
    async def handle_command(self, intent: str, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle finance-related commands"""
        try:
            if intent == "financial_status":
                return await self._get_financial_status()
            elif intent == "track_expense":
                return await self._track_expense(entities, parameters)
            elif intent == "budget_status":
                return await self._get_budget_status()
            elif intent == "investment_summary":
                return await self._get_investment_summary()
            else:
                return {
                    "success": False,
                    "error": f"Unknown finance command: {intent}"
                }
                
        except Exception as e:
            logger.error(f"❌ Error handling finance command: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_financial_status(self) -> Dict[str, Any]:
        """Get overall financial status"""
        try:
            # Calculate totals
            total_assets = sum(acc["balance"] for acc in self.accounts.values() if acc["balance"] > 0)
            total_liabilities = abs(sum(acc["balance"] for acc in self.accounts.values() if acc["balance"] < 0))
            net_worth = total_assets - total_liabilities
            
            # Get recent transactions
            recent_transactions = []
            if self.db_manager:
                # This would fetch from financial_transactions table
                pass
            
            # Mock recent transactions
            recent_transactions = await self._generate_mock_transactions()
            
            # Calculate monthly cash flow
            monthly_income = sum(t["amount"] for t in recent_transactions if t["type"] == "income")
            monthly_expenses = sum(abs(t["amount"]) for t in recent_transactions if t["type"] == "expense")
            monthly_cash_flow = monthly_income - monthly_expenses
            
            status_message = f"Financial Status: Net worth ${net_worth:,.2f}. "
            status_message += f"Monthly cash flow: ${monthly_cash_flow:,.2f}. "
            
            if monthly_cash_flow > 0:
                status_message += "Positive cash flow - good financial health."
            else:
                status_message += "Negative cash flow - consider reviewing expenses."
            
            return {
                "success": True,
                "result": {
                    "net_worth": net_worth,
                    "total_assets": total_assets,
                    "total_liabilities": total_liabilities,
                    "accounts": self.accounts,
                    "monthly_cash_flow": monthly_cash_flow,
                    "recent_transactions": recent_transactions[:5],  # Last 5 transactions
                    "message": status_message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting financial status: {e}")
            return {"success": False, "error": str(e)}
    
    async def _track_expense(self, entities: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Track a new expense"""
        try:
            amount = parameters.get("amount") or entities.get("amount")
            category = parameters.get("category") or entities.get("category", "miscellaneous")
            description = parameters.get("description") or entities.get("description", "Expense")
            
            if not amount:
                return {
                    "success": False,
                    "error": "Amount is required to track expense"
                }
            
            # Convert amount to float
            try:
                amount = float(amount)
                if amount <= 0:
                    return {
                        "success": False,
                        "error": "Amount must be positive"
                    }
            except (ValueError, TypeError):
                return {
                    "success": False,
                    "error": "Invalid amount format"
                }
            
            # Store transaction
            if self.db_manager:
                transaction_id = await self.db_manager.add_financial_transaction({
                    "transaction_type": "expense",
                    "category": category,
                    "amount": -amount,  # Negative for expense
                    "description": description,
                    "date": datetime.now().date()
                })
            
            # Update budget tracking
            if category in self.budget_categories:
                self.budget_categories[category]["spent"] += amount
            
            return {
                "success": True,
                "result": {
                    "amount": amount,
                    "category": category,
                    "description": description,
                    "remaining_budget": self.budget_categories.get(category, {}).get("budget", 0) - 
                                     self.budget_categories.get(category, {}).get("spent", 0),
                    "message": f"Tracked expense: ${amount:.2f} for {category}"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error tracking expense: {e}")
            return {"success": False, "error": str(e)}
    
    async def _get_budget_status(self) -> Dict[str, Any]:
        """Get budget status and spending analysis"""
        try:
            budget_analysis = {}
            total_budget = 0
            total_spent = 0
            over_budget_categories = []
            
            for category, data in self.budget_categories.items():
                budget = data["budget"]
                spent = data["spent"]
                remaining = budget - spent
                percentage = (spent / budget * 100) if budget > 0 else 0
                
                budget_analysis[category] = {
                    "budget": budget,
                    "spent": spent,
                    "remaining": remaining,
                    "percentage": percentage,
                    "status": "over" if spent > budget else "under"
                }
                
                total_budget += budget
                total_spent += spent
                
                if spent > budget:
                    over_budget_categories.append(category)
            
            overall_percentage = (total_spent / total_budget * 100) if total_budget > 0 else 0
            
            status_message = f"Budget Status: {overall_percentage:.1f}% of monthly budget used. "
            
            if over_budget_categories:
                status_message += f"Over budget in: {', '.join(over_budget_categories)}. "
            else:
                status_message += "All categories within budget. "
            
            return {
                "success": True,
                "result": {
                    "budget_analysis": budget_analysis,
                    "total_budget": total_budget,
                    "total_spent": total_spent,
                    "overall_percentage": overall_percentage,
                    "over_budget_categories": over_budget_categories,
                    "message": status_message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting budget status: {e}")
            return {"success": False, "error": str(e)}
    
    async def _get_investment_summary(self) -> Dict[str, Any]:
        """Get investment portfolio summary"""
        try:
            # Mock investment data
            portfolio = {
                "stocks": {
                    "value": 30000,
                    "change_24h": 450.50,
                    "change_percent": 1.52
                },
                "bonds": {
                    "value": 10000,
                    "change_24h": -25.00,
                    "change_percent": -0.25
                },
                "crypto": {
                    "value": 5000,
                    "change_24h": 125.75,
                    "change_percent": 2.58
                }
            }
            
            total_value = sum(asset["value"] for asset in portfolio.values())
            total_change = sum(asset["change_24h"] for asset in portfolio.values())
            total_change_percent = (total_change / (total_value - total_change)) * 100
            
            status_message = f"Investment Portfolio: ${total_value:,.2f} total value. "
            
            if total_change > 0:
                status_message += f"Up ${total_change:.2f} ({total_change_percent:+.2f}%) today."
            else:
                status_message += f"Down ${abs(total_change):.2f} ({total_change_percent:.2f}%) today."
            
            return {
                "success": True,
                "result": {
                    "portfolio": portfolio,
                    "total_value": total_value,
                    "total_change": total_change,
                    "total_change_percent": total_change_percent,
                    "message": status_message
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting investment summary: {e}")
            return {"success": False, "error": str(e)}
    
    async def _generate_mock_transactions(self) -> List[Dict[str, Any]]:
        """Generate mock transaction data"""
        import random
        
        transactions = []
        categories = ["food", "transportation", "utilities", "entertainment", "income"]
        
        for i in range(10):
            category = random.choice(categories)
            is_income = category == "income"
            
            transaction = {
                "id": i + 1,
                "type": "income" if is_income else "expense",
                "category": "salary" if is_income else category,
                "amount": random.randint(50, 500) if not is_income else random.randint(2000, 5000),
                "description": f"Mock {category} transaction",
                "date": (datetime.now() - timedelta(days=random.randint(1, 30))).date().isoformat(),
                "account": "checking"
            }
            
            if not is_income:
                transaction["amount"] = -transaction["amount"]
            
            transactions.append(transaction)
        
        return sorted(transactions, key=lambda x: x["date"], reverse=True)
    
    async def get_spending_analysis(self, days: int = 30) -> Dict[str, Any]:
        """Get spending analysis for specified period"""
        try:
            # Mock spending analysis
            analysis = {
                "period_days": days,
                "total_spent": 2450.75,
                "average_daily": 81.69,
                "top_categories": [
                    {"category": "food", "amount": 680.25, "percentage": 27.8},
                    {"category": "transportation", "amount": 420.50, "percentage": 17.2},
                    {"category": "utilities", "amount": 350.00, "percentage": 14.3}
                ],
                "trends": {
                    "compared_to_previous_period": -5.2,  # Percentage change
                    "trend_direction": "decreasing"
                }
            }
            
            return {
                "success": True,
                "analysis": analysis
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting spending analysis: {e}")
            return {"success": False, "error": str(e)}
    
    async def set_budget(self, category: str, amount: float) -> Dict[str, Any]:
        """Set budget for a category"""
        try:
            if amount <= 0:
                return {
                    "success": False,
                    "error": "Budget amount must be positive"
                }
            
            self.budget_categories[category] = {
                "budget": amount,
                "spent": self.budget_categories.get(category, {}).get("spent", 0)
            }
            
            # Save to database
            if self.db_manager:
                await self.db_manager.update_system_setting(
                    1, "budget_categories", self.budget_categories, "json"
                )
            
            return {
                "success": True,
                "result": {
                    "category": category,
                    "budget": amount,
                    "message": f"Budget for {category} set to ${amount:.2f}"
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Error setting budget: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_status(self) -> Dict[str, Any]:
        """Get module status"""
        total_accounts = len(self.accounts)
        total_balance = sum(acc["balance"] for acc in self.accounts.values() if acc["balance"] > 0)
        
        return {
            "initialized": self.is_initialized,
            "total_accounts": total_accounts,
            "total_balance": total_balance,
            "budget_categories": len(self.budget_categories)
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            logger.info("✅ Finance Module cleanup completed")
        except Exception as e:
            logger.error(f"❌ Error during Finance cleanup: {e}")