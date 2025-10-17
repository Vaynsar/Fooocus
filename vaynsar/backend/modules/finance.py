"""
Financial Management Module for VAYNSAR
Portfolio tracking, budgeting, and financial analysis
"""

import asyncio
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class AssetType(Enum):
    """Types of financial assets"""
    STOCK = "stock"
    CRYPTO = "cryptocurrency"
    BOND = "bond"
    CASH = "cash"
    REAL_ESTATE = "real_estate"
    OTHER = "other"


class Transaction:
    """Financial transaction"""
    
    def __init__(
        self,
        transaction_id: str,
        transaction_type: str,
        amount: float,
        category: str,
        description: str,
        timestamp: Optional[datetime] = None
    ):
        self.transaction_id = transaction_id
        self.transaction_type = transaction_type  # income, expense, investment
        self.amount = amount
        self.category = category
        self.description = description
        self.timestamp = timestamp or datetime.now()
    
    def to_dict(self):
        return {
            "id": self.transaction_id,
            "type": self.transaction_type,
            "amount": self.amount,
            "category": self.category,
            "description": self.description,
            "timestamp": self.timestamp.isoformat()
        }


class Portfolio:
    """Investment portfolio"""
    
    def __init__(self):
        self.holdings: Dict[str, Dict] = {}
        self.transactions: List[Dict] = []
    
    def add_holding(
        self,
        symbol: str,
        asset_type: AssetType,
        quantity: float,
        purchase_price: float,
        purchase_date: Optional[datetime] = None
    ):
        """
        Add asset to portfolio
        
        Args:
            symbol: Asset symbol/ticker
            asset_type: Type of asset
            quantity: Number of units
            purchase_price: Price per unit at purchase
            purchase_date: Date of purchase
        """
        if symbol not in self.holdings:
            self.holdings[symbol] = {
                "asset_type": asset_type.value,
                "quantity": 0,
                "total_cost": 0,
                "transactions": []
            }
        
        holding = self.holdings[symbol]
        holding["quantity"] += quantity
        holding["total_cost"] += quantity * purchase_price
        
        transaction = {
            "type": "buy",
            "quantity": quantity,
            "price": purchase_price,
            "date": (purchase_date or datetime.now()).isoformat()
        }
        holding["transactions"].append(transaction)
        
        logger.info(f"Added {quantity} {symbol} @ ${purchase_price}")
    
    def remove_holding(
        self,
        symbol: str,
        quantity: float,
        sale_price: float,
        sale_date: Optional[datetime] = None
    ) -> Optional[float]:
        """
        Remove asset from portfolio
        
        Args:
            symbol: Asset symbol
            quantity: Number of units to sell
            sale_price: Sale price per unit
            sale_date: Date of sale
            
        Returns:
            Profit/loss from sale
        """
        if symbol not in self.holdings:
            logger.error(f"Asset not in portfolio: {symbol}")
            return None
        
        holding = self.holdings[symbol]
        
        if holding["quantity"] < quantity:
            logger.error(f"Insufficient quantity: have {holding['quantity']}, trying to sell {quantity}")
            return None
        
        # Calculate average cost basis
        avg_cost = holding["total_cost"] / holding["quantity"]
        
        # Update holding
        holding["quantity"] -= quantity
        holding["total_cost"] -= quantity * avg_cost
        
        transaction = {
            "type": "sell",
            "quantity": quantity,
            "price": sale_price,
            "date": (sale_date or datetime.now()).isoformat()
        }
        holding["transactions"].append(transaction)
        
        # Calculate profit/loss
        profit_loss = (sale_price - avg_cost) * quantity
        
        logger.info(f"Sold {quantity} {symbol} @ ${sale_price} (P/L: ${profit_loss:.2f})")
        
        # Remove if quantity is 0
        if holding["quantity"] == 0:
            del self.holdings[symbol]
        
        return profit_loss
    
    async def get_current_prices(self) -> Dict[str, float]:
        """
        Get current prices for all holdings
        
        Returns:
            Dictionary of symbol -> price
        """
        prices = {}
        
        for symbol, holding in self.holdings.items():
            asset_type = holding["asset_type"]
            
            if asset_type == "stock":
                price = await self._get_stock_price(symbol)
            elif asset_type == "cryptocurrency":
                price = await self._get_crypto_price(symbol)
            else:
                # Use average cost as placeholder
                price = holding["total_cost"] / holding["quantity"] if holding["quantity"] > 0 else 0
            
            prices[symbol] = price
        
        return prices
    
    async def _get_stock_price(self, symbol: str) -> float:
        """Get current stock price"""
        try:
            import aiohttp
            
            # Using Alpha Vantage API (free tier)
            api_key = "demo"  # Replace with actual API key
            url = f"https://www.alphavantage.co/query"
            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": symbol,
                "apikey": api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        quote = data.get("Global Quote", {})
                        price = float(quote.get("05. price", 0))
                        return price
        
        except Exception as e:
            logger.error(f"Error getting stock price for {symbol}: {e}")
        
        return 0.0
    
    async def _get_crypto_price(self, symbol: str) -> float:
        """Get current cryptocurrency price"""
        try:
            import aiohttp
            
            # Using CoinGecko API (free)
            url = f"https://api.coingecko.com/api/v3/simple/price"
            params = {
                "ids": symbol.lower(),
                "vs_currencies": "usd"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        price = data.get(symbol.lower(), {}).get("usd", 0)
                        return price
        
        except Exception as e:
            logger.error(f"Error getting crypto price for {symbol}: {e}")
        
        return 0.0
    
    async def calculate_portfolio_value(self) -> Dict:
        """
        Calculate current portfolio value
        
        Returns:
            Portfolio valuation
        """
        current_prices = await self.get_current_prices()
        
        total_value = 0
        total_cost = 0
        asset_values = {}
        
        for symbol, holding in self.holdings.items():
            current_price = current_prices.get(symbol, 0)
            quantity = holding["quantity"]
            cost = holding["total_cost"]
            
            value = current_price * quantity
            total_value += value
            total_cost += cost
            
            asset_values[symbol] = {
                "quantity": quantity,
                "cost_basis": cost,
                "current_value": value,
                "profit_loss": value - cost,
                "profit_loss_percent": ((value - cost) / cost * 100) if cost > 0 else 0
            }
        
        return {
            "total_value": total_value,
            "total_cost": total_cost,
            "total_profit_loss": total_value - total_cost,
            "total_profit_loss_percent": ((total_value - total_cost) / total_cost * 100) if total_cost > 0 else 0,
            "holdings": asset_values
        }


class BudgetManager:
    """
    Budget management and expense tracking
    """
    
    def __init__(self):
        self.transactions: List[Transaction] = []
        self.budgets: Dict[str, float] = {
            "groceries": 500,
            "dining": 300,
            "transportation": 200,
            "entertainment": 150,
            "utilities": 300,
            "shopping": 200,
            "other": 100
        }
    
    def add_transaction(
        self,
        transaction_type: str,
        amount: float,
        category: str,
        description: str
    ):
        """Add financial transaction"""
        transaction_id = f"txn_{datetime.now().timestamp()}"
        
        transaction = Transaction(
            transaction_id,
            transaction_type,
            amount,
            category,
            description
        )
        
        self.transactions.append(transaction)
        logger.info(f"Transaction added: {transaction_type} ${amount} ({category})")
    
    def get_monthly_summary(self, year: int, month: int) -> Dict:
        """
        Get financial summary for specific month
        
        Args:
            year: Year
            month: Month (1-12)
            
        Returns:
            Monthly summary
        """
        # Filter transactions for this month
        month_transactions = [
            t for t in self.transactions
            if t.timestamp.year == year and t.timestamp.month == month
        ]
        
        total_income = sum(
            t.amount for t in month_transactions
            if t.transaction_type == "income"
        )
        
        total_expenses = sum(
            t.amount for t in month_transactions
            if t.transaction_type == "expense"
        )
        
        # Category breakdown
        category_expenses = {}
        for t in month_transactions:
            if t.transaction_type == "expense":
                category_expenses[t.category] = category_expenses.get(t.category, 0) + t.amount
        
        return {
            "year": year,
            "month": month,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net": total_income - total_expenses,
            "category_breakdown": category_expenses,
            "transaction_count": len(month_transactions)
        }
    
    def check_budget_status(self) -> Dict[str, Dict]:
        """
        Check budget status for current month
        
        Returns:
            Budget vs actual for each category
        """
        now = datetime.now()
        summary = self.get_monthly_summary(now.year, now.month)
        
        status = {}
        for category, budget in self.budgets.items():
            spent = summary["category_breakdown"].get(category, 0)
            remaining = budget - spent
            percentage = (spent / budget * 100) if budget > 0 else 0
            
            status[category] = {
                "budget": budget,
                "spent": spent,
                "remaining": remaining,
                "percentage": percentage,
                "over_budget": spent > budget
            }
        
        return status
    
    def set_budget(self, category: str, amount: float):
        """Set budget for category"""
        self.budgets[category] = amount
        logger.info(f"Budget set: {category} = ${amount}")
    
    def detect_unusual_spending(self) -> List[str]:
        """Detect unusual spending patterns"""
        alerts = []
        
        # Get current month summary
        now = datetime.now()
        current = self.get_monthly_summary(now.year, now.month)
        
        # Get previous month for comparison
        prev_date = now - timedelta(days=30)
        previous = self.get_monthly_summary(prev_date.year, prev_date.month)
        
        # Compare categories
        for category in set(current["category_breakdown"].keys()) | set(previous["category_breakdown"].keys()):
            current_amount = current["category_breakdown"].get(category, 0)
            previous_amount = previous["category_breakdown"].get(category, 0)
            
            if previous_amount > 0:
                increase = ((current_amount - previous_amount) / previous_amount) * 100
                
                if increase > 50:
                    alerts.append(f"{category} spending increased by {increase:.1f}%")
        
        return alerts


class FinancialAnalyzer:
    """
    Financial analysis and recommendations
    """
    
    def __init__(self):
        pass
    
    def calculate_net_worth(
        self,
        assets: Dict[str, float],
        liabilities: Dict[str, float]
    ) -> Dict:
        """
        Calculate net worth
        
        Args:
            assets: Dictionary of assets and values
            liabilities: Dictionary of liabilities and values
            
        Returns:
            Net worth calculation
        """
        total_assets = sum(assets.values())
        total_liabilities = sum(liabilities.values())
        net_worth = total_assets - total_liabilities
        
        return {
            "total_assets": total_assets,
            "total_liabilities": total_liabilities,
            "net_worth": net_worth,
            "assets": assets,
            "liabilities": liabilities
        }
    
    def calculate_savings_rate(
        self,
        income: float,
        expenses: float
    ) -> float:
        """
        Calculate savings rate
        
        Args:
            income: Monthly income
            expenses: Monthly expenses
            
        Returns:
            Savings rate percentage
        """
        if income == 0:
            return 0
        
        savings = income - expenses
        return (savings / income) * 100
    
    def project_savings(
        self,
        current_savings: float,
        monthly_contribution: float,
        annual_return_rate: float,
        years: int
    ) -> List[Dict]:
        """
        Project future savings with compound interest
        
        Args:
            current_savings: Current savings amount
            monthly_contribution: Monthly contribution
            annual_return_rate: Expected annual return (e.g., 0.07 for 7%)
            years: Number of years to project
            
        Returns:
            List of yearly projections
        """
        projections = []
        balance = current_savings
        monthly_rate = annual_return_rate / 12
        
        for year in range(1, years + 1):
            for month in range(12):
                balance += monthly_contribution
                balance *= (1 + monthly_rate)
            
            projections.append({
                "year": year,
                "balance": round(balance, 2),
                "contributions": round(monthly_contribution * 12 * year, 2),
                "interest_earned": round(balance - current_savings - (monthly_contribution * 12 * year), 2)
            })
        
        return projections


class FinanceModule:
    """
    Main financial management module
    """
    
    def __init__(self):
        self.portfolio = Portfolio()
        self.budget = BudgetManager()
        self.analyzer = FinancialAnalyzer()
    
    async def get_financial_summary(self) -> Dict:
        """Get comprehensive financial summary"""
        portfolio_value = await self.portfolio.calculate_portfolio_value()
        
        now = datetime.now()
        monthly_summary = self.budget.get_monthly_summary(now.year, now.month)
        budget_status = self.budget.check_budget_status()
        
        return {
            "date": now.isoformat(),
            "portfolio": portfolio_value,
            "monthly_finances": monthly_summary,
            "budget_status": budget_status
        }
    
    async def generate_financial_advice(self) -> List[str]:
        """Generate financial recommendations"""
        advice = []
        
        # Check budget
        budget_status = self.budget.check_budget_status()
        over_budget = [cat for cat, status in budget_status.items() if status["over_budget"]]
        
        if over_budget:
            advice.append(f"You're over budget in: {', '.join(over_budget)}")
        
        # Check unusual spending
        unusual = self.budget.detect_unusual_spending()
        advice.extend(unusual)
        
        # Check portfolio
        portfolio_value = await self.portfolio.calculate_portfolio_value()
        if portfolio_value["total_profit_loss_percent"] < -10:
            advice.append("Your portfolio is down more than 10%. Consider reviewing your investments.")
        
        return advice


if __name__ == "__main__":
    # Test finance module
    async def test_finance():
        finance = FinanceModule()
        
        # Add portfolio holdings
        finance.portfolio.add_holding("AAPL", AssetType.STOCK, 10, 150.0)
        finance.portfolio.add_holding("bitcoin", AssetType.CRYPTO, 0.5, 40000.0)
        
        # Add transactions
        finance.budget.add_transaction("income", 5000, "salary", "Monthly salary")
        finance.budget.add_transaction("expense", 200, "groceries", "Weekly groceries")
        finance.budget.add_transaction("expense", 100, "dining", "Restaurant")
        
        # Get summary
        summary = await finance.get_financial_summary()
        print(json.dumps(summary, indent=2))
    
    asyncio.run(test_finance())
