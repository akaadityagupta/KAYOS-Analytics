from gnews import GNews

class NewsCollector:
    def __init__(self):
        # Initializing for Indian English news
        self.google_news = GNews(language='en', country='IN', period='2d', max_results=5)

    def get_ticker_news(self, ticker_name: str):
        """
        Fetches the latest 5 headlines for a specific stock ticker.
        """
        try:
            # Search query like "Reliance Industries Stock News"
            search_query = f"{ticker_name} stock news"
            news_items = self.google_news.get_news(search_query)
            
            if not news_items:
                return ["No recent news found for this ticker."]
            
            # Extract just the titles for our NLP engine
            return [item['title'] for item in news_items]
        except Exception as e:
            return [f"Error fetching news: {str(e)}"]