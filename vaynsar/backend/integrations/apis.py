"""
External API Integrations for VAYNSAR
Weather, news, communication platforms, etc.
"""

import asyncio
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class WeatherAPI:
    """
    Weather information API
    """
    
    def __init__(self, api_key: str = ""):
        self.api_key = api_key
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    async def get_current_weather(self, location: str) -> Dict:
        """Get current weather"""
        try:
            import aiohttp
            
            params = {
                "q": location,
                "appid": self.api_key,
                "units": "metric"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/weather", params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return {
                            "location": data["name"],
                            "temperature": data["main"]["temp"],
                            "feels_like": data["main"]["feels_like"],
                            "humidity": data["main"]["humidity"],
                            "description": data["weather"][0]["description"],
                            "wind_speed": data["wind"]["speed"]
                        }
        
        except Exception as e:
            logger.error(f"Error getting weather: {e}")
        
        return {}
    
    async def get_forecast(self, location: str, days: int = 5) -> List[Dict]:
        """Get weather forecast"""
        try:
            import aiohttp
            
            params = {
                "q": location,
                "appid": self.api_key,
                "units": "metric",
                "cnt": days
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/forecast", params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return [
                            {
                                "date": item["dt_txt"],
                                "temperature": item["main"]["temp"],
                                "description": item["weather"][0]["description"]
                            }
                            for item in data["list"]
                        ]
        
        except Exception as e:
            logger.error(f"Error getting forecast: {e}")
        
        return []


class NewsAPI:
    """
    News aggregation API
    """
    
    def __init__(self, api_key: str = ""):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2"
    
    async def get_top_headlines(
        self,
        category: str = "general",
        country: str = "us",
        limit: int = 10
    ) -> List[Dict]:
        """Get top headlines"""
        try:
            import aiohttp
            
            params = {
                "apiKey": self.api_key,
                "category": category,
                "country": country,
                "pageSize": limit
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.base_url}/top-headlines", params=params) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return [
                            {
                                "title": article["title"],
                                "description": article["description"],
                                "url": article["url"],
                                "source": article["source"]["name"],
                                "published": article["publishedAt"]
                            }
                            for article in data.get("articles", [])
                        ]
        
        except Exception as e:
            logger.error(f"Error getting news: {e}")
        
        return []


class EmailHandler:
    """
    Email integration (IMAP/SMTP)
    """
    
    def __init__(
        self,
        imap_server: str,
        smtp_server: str,
        email: str,
        password: str
    ):
        self.imap_server = imap_server
        self.smtp_server = smtp_server
        self.email = email
        self.password = password
    
    async def check_new_emails(self, folder: str = "INBOX") -> List[Dict]:
        """Check for new emails"""
        try:
            import imaplib
            import email
            from email.header import decode_header
            
            # Connect to IMAP
            mail = imaplib.IMAP4_SSL(self.imap_server)
            mail.login(self.email, self.password)
            mail.select(folder)
            
            # Search for unseen emails
            status, messages = mail.search(None, "UNSEEN")
            
            emails = []
            
            for num in messages[0].split():
                status, data = mail.fetch(num, "(RFC822)")
                
                msg = email.message_from_bytes(data[0][1])
                
                subject = decode_header(msg["Subject"])[0][0]
                if isinstance(subject, bytes):
                    subject = subject.decode()
                
                from_ = msg.get("From")
                
                emails.append({
                    "from": from_,
                    "subject": subject,
                    "date": msg.get("Date")
                })
            
            mail.close()
            mail.logout()
            
            return emails
        
        except Exception as e:
            logger.error(f"Error checking emails: {e}")
            return []
    
    async def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        html: bool = False
    ) -> bool:
        """Send email"""
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart("alternative")
            msg["From"] = self.email
            msg["To"] = to
            msg["Subject"] = subject
            
            content_type = "html" if html else "plain"
            msg.attach(MIMEText(body, content_type))
            
            # Send email
            with smtplib.SMTP_SSL(self.smtp_server, 465) as server:
                server.login(self.email, self.password)
                server.send_message(msg)
            
            logger.info(f"Email sent to {to}")
            return True
        
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False


class NotificationService:
    """
    Push notification service (Pushover, Telegram, etc.)
    """
    
    def __init__(self, pushover_token: str = "", telegram_token: str = ""):
        self.pushover_token = pushover_token
        self.telegram_token = telegram_token
    
    async def send_pushover(
        self,
        user_key: str,
        message: str,
        title: str = "VAYNSAR",
        priority: int = 0
    ) -> bool:
        """Send Pushover notification"""
        try:
            import aiohttp
            
            data = {
                "token": self.pushover_token,
                "user": user_key,
                "message": message,
                "title": title,
                "priority": priority
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post("https://api.pushover.net/1/messages.json", data=data) as resp:
                    return resp.status == 200
        
        except Exception as e:
            logger.error(f"Error sending Pushover notification: {e}")
            return False
    
    async def send_telegram(
        self,
        chat_id: str,
        message: str
    ) -> bool:
        """Send Telegram message"""
        try:
            import aiohttp
            
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                "chat_id": chat_id,
                "text": message
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as resp:
                    return resp.status == 200
        
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False


class CalendarAPI:
    """
    Calendar integration (Google Calendar)
    """
    
    def __init__(self, credentials_file: str):
        self.credentials_file = credentials_file
        self.service = None
    
    async def get_upcoming_events(self, days: int = 7) -> List[Dict]:
        """Get upcoming calendar events"""
        try:
            from google.oauth2 import service_account
            from googleapiclient.discovery import build
            from datetime import timedelta
            
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_file,
                scopes=['https://www.googleapis.com/auth/calendar.readonly']
            )
            
            service = build('calendar', 'v3', credentials=credentials)
            
            now = datetime.utcnow().isoformat() + 'Z'
            end_date = (datetime.utcnow() + timedelta(days=days)).isoformat() + 'Z'
            
            events_result = service.events().list(
                calendarId='primary',
                timeMin=now,
                timeMax=end_date,
                maxResults=20,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            return [
                {
                    "summary": event["summary"],
                    "start": event["start"].get("dateTime", event["start"].get("date")),
                    "end": event["end"].get("dateTime", event["end"].get("date")),
                    "location": event.get("location", "")
                }
                for event in events
            ]
        
        except Exception as e:
            logger.error(f"Error getting calendar events: {e}")
            return []


class APIManager:
    """
    Main API manager coordinating all external APIs
    """
    
    def __init__(self, config: Dict):
        self.weather = WeatherAPI(config.get("weather_api_key", ""))
        self.news = NewsAPI(config.get("news_api_key", ""))
        self.notifications = NotificationService(
            config.get("pushover_token", ""),
            config.get("telegram_token", "")
        )
    
    async def get_daily_briefing(self, location: str) -> Dict:
        """Get daily briefing with weather and news"""
        weather = await self.weather.get_current_weather(location)
        news = await self.news.get_top_headlines(limit=5)
        
        return {
            "date": datetime.now().isoformat(),
            "weather": weather,
            "top_news": news
        }


if __name__ == "__main__":
    # Test APIs
    async def test_apis():
        api_manager = APIManager({
            "weather_api_key": "your_key",
            "news_api_key": "your_key"
        })
        
        briefing = await api_manager.get_daily_briefing("New York")
        print(f"Daily briefing: {briefing}")
    
    asyncio.run(test_apis())
