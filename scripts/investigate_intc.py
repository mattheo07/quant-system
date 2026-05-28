import sys
import os
sys.path.append(os.path.abspath("."))

from src.storage.database import load_prices

prices = load_prices(["INTC"])
prices = prices.sort_values("date")

print("First 5 rows:")
print(prices.head())
print("\nLast 5 rows:")
print(prices.tail())
print("\nLowest prices:")
print(prices.nsmallest(5, "adjusted_close")[["date", "adjusted_close"]])
print("\nHighest prices:")
print(prices.nlargest(5, "adjusted_close")[["date", "adjusted_close"]])

recent = prices.tail(252)
print(f"\nPrice ~252 trading days ago: {recent['adjusted_close'].iloc[0]:.2f}")
print(f"Price ~21 days ago: {prices['adjusted_close'].iloc[-21]:.2f}")
print(f"Most recent price: {prices['adjusted_close'].iloc[-1]:.2f}")