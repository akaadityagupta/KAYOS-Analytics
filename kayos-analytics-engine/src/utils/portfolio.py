class PortfolioAnalytics:
    SECTOR_MAP = {
        "INFY": "IT", "TCS": "IT", "WIPRO": "IT",
        "RELIANCE": "Energy", "ONGC": "Energy",
        "HDFCBANK": "Banking", "ICICIBANK": "Banking"
    }

    def check_concentration(self, current_holdings, new_ticker):
        
        new_sector = self.SECTOR_MAP.get(new_ticker, "Unknown")
        sector_counts = {}

        # Add new ticker to simulation
        temp_holdings = list(current_holdings.keys()) + [new_ticker]
        
        for ticker in temp_holdings:
            sector = self.SECTOR_MAP.get(ticker, "Other")
            sector_counts[sector] = sector_counts.get(sector, 0) + 1
        
        
        total = len(temp_holdings)
        risk_flags = []
        for sector, count in sector_counts.items():
            if (count / total) > 0.5:
                risk_flags.append(f"Concentration Risk: {sector} sector is {int((count/total)*100)}% of your portfolio.")
        
        return risk_flags