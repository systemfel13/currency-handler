from typing import Any
from datetime import datetime
from currencyhandler import CurrencyHandler
import errors

# None = denna funktion ska inte returnera något
def main() -> None:
    """
    This function:
    1. Creates an instance of the CurrencyHandler class
    2. Displays a menu of options to the user
    3. Handles user input and call the appropriate methods of the CurrencyHandler
    4. Provides a loop to allow multiple operations in a single session
    5. Handles any errors or exceptions that may occur during operation

    Menu options:
    [0] - List all currencies
    [1] - Convert USD to a currency of choice
    [2] - Manually refresh the data (fetch new currency data)
    [3] - Export the data to JSON
    [4] - Convert from any currency to any currency
    [5] - Get historical exchange rate
    [6] - List historical rates for a currency
    [7] - Exit the application
    """

    # Creates an object of the class CurrencyHandler
    currency_handler = CurrencyHandler()

    # while-loop with the menu
    while True:
        print("\nCurrency Converter Menu:")
        print("[0] - List all currencies")
        print("[1] - Convert USD to a currency of choice")
        print("[2] - Refresh the data (fetch new currency data)")
        print("[3] - Export the data to JSON")
        print("[4] - Convert from any currency to any currency")
        print("[5] - Get historical exchange rate")
        print("[6] - Get rate trend for a currency")
        print("[7] - Exit the application")

        # Tar in data från användaren
        choice = input("Enter your choice (0-7): ")

        # if-satser för användarens val
        if choice == "0":
            try:
                currency_handler.fetch_currency_data() # Anropar fetch_currency_data
                listed_currencies = currency_handler.list_currencies() # Anropar list_currencies och sparar resultatet i variabeln listed_currencies
                # for-loop som går igenom (itererar) varje element och skriver ut varje valuta en efter en
                for currency in listed_currencies:
                    print(currency)
            except errors.FetchingDataError:
                print("There was an error fetching data. Please try again later.")

        elif choice == "1":
            while True:
                # upper: gör inputen till stora bokstäver, strip: tar bort extra mellanslag
                to_currency = input("Enter the 3-letter code of the currency to convert to: ").upper().strip()
                # Kontrollerar om to_currency finns i rates, om inte skriver den ut ett felmeddelande
                if to_currency not in currency_handler.rates:
                    print("Invalid currency code. Please try again.")
                    continue # Låter användaren fortsätta tills korrekt input skrivs in
                break # Bryter loopen när användaren skriver in korrekt input

            while True:
                amount = float(input("Enter the amount in USD: "))
                if amount <= 0:
                    print("Invalid amount, can not be negative or zero. Please try again.")
                    continue # Låter användaren fortsätta tills korrekt input skrivs in
                break # Bryter loopen när användaren skriver in korrekt input

            # Anropar convert_from_usd och sparar svaret i variabeln result
            # to_currency=to_currency, amount=amount: namngivna argument, säger vilken parameter varje värde ska gå till
            # Variablerna to_currency och amount skickas till funktionens parametrar med samma namn
            result = currency_handler.convert_from_usd(to_currency=to_currency, amount=amount)
            print(result)

        elif choice == "2":
            try:
                currency_data = currency_handler.fetch_currency_data() # Anropar fetch_currency_data och sparar svaret i variabeln currency_data
                # Hämtar och skriver ut värdena på nycklarna base och timestamp från dictionaryn som fetch_currency_data returnerar och som är sparad i currency_data
                print(f"Base currency: {currency_data["base"]}")
                print(f"Timestamp: {currency_data["timestamp"]}")
                # for-loop för att iterera (gå igenom) alla nyckel-värde-par i dictionaryn rates
                # item: funktion för att returnera alla nyckel-värde-par i en dictionary
                # För varje par sparas currency_code = nyckeln (valutakoden) och rates = värdet (växelkursen)
                for currency_code, rates in currency_data["rates"].items():
                    print(f"{currency_code}: {rates} ")
            except errors.FetchingDataError:
                print("There was an error fetching data. Please try again later.")

        elif choice == "3":
            try:
                currency_handler.export_to_json() # Anropar export_to_json
            except IOError:
                print("\nThere was an error writing the file. Please try again.") # Skriver ut ett felmeddelande om filen inte lyckas skrivas
                continue # Hoppar tillbaka till början av loopen
            else:
                print("\nExport to JSON completed")

        elif choice == "4":
            while True:
                from_currency = input("Enter the 3-letter code of the currency you want to convert from: ").upper().strip()
                # Kontrollerar om användarens input finns i dictionaryn rates
                if from_currency not in currency_handler.rates:
                    print("Invalid currency code. Please try again.")
                    continue # Hoppar tillbaka till början av loopen, låter användaren fortsätta tills korrekt input skrivs in
                break # Bryter loopen när användaren skriver in korrekt input

            while True:
                to_currency = input("Enter the 3-letter code of the currency you want to convert to: ").upper().strip()
                # Kontrollerar om användarens input finns i dictionaryn rates
                if to_currency not in currency_handler.rates:
                    print("Invalid currency code. Please try again.")
                    continue # Hoppar tillbaka till början av loopen, låter användaren fortsätta tills korrekt input skrivs in
                break # Bryter loopen när användaren skriver in korrekt input

            while True:
                amount = float(input("Enter the amount: "))
                if amount <= 0:
                    print("Amount can not be negative or zero. Please try again.")
                    continue
                break

            # Anropar convert_any_currency och sparar svaret i variabeln result
            # from_currency=from_currency, to_currency=to_currency, amount=amount: namngivna argument, säger vilken parameter varje värde ska gå till
            # Variablerna skickas till funktionens parametrar med samma namn
            result = currency_handler.convert_any_currency(from_currency=from_currency, to_currency=to_currency, amount=amount)
            print(result)

        elif choice == "5":
            while True:
                date = input("Enter a date to get historial rate from (YYYY-MM-DD): ").upper().strip()
                try:
                    date = datetime.strptime(date, "%Y-%m-%d") # Parsing the user input into a datetime object
                    date_str = date.strftime("%Y-%m-%d") # Converting the datetime object back to a string
                    if date > datetime.now(): # Checks if the date is in the future
                        print("Date can not be in the future. Please try again.")
                        continue
                    if date <= datetime(1998, 12, 31): # Checks if the date is before 1999-01-01, the API is currently only going back to that date
                        print("The historical rate is only going back to 1st January 1999. Please enter a date after that.")
                        continue
                except ValueError:
                    print("Invalid date. Please enter a date in the format YYYY-MM-DD.")
                    continue
                break

            while True:
                taget_currency = input("Enter the 3-letter currency code you want to see historical rate on: ").upper().strip()
                try:
                    # Anropar get_historical_rate och sparar svaret i variabeln historical_rate
                    # Med namngivna argument som säger vilken parameter värdet ska gå till (date_str=date_str, base_currency="USD")
                    historical_rate = currency_handler.get_historical_rate(date_str=date_str, base_currency="USD") # The free API only allow USD as base currency
                except errors.FetchingDataError:
                    print("Error fetching historical data. Please try again later.")
                # Kontrollerar om target_currency finns i dictionaryn rates
                if taget_currency not in historical_rate["rates"]:
                    print("Invalid currency code. Please try again.")
                    continue # Hoppar tillbaka till början av loopen, låter användaren fortsätta tills korrekt input skrivs in
                rate = historical_rate["rates"][taget_currency] # Hämtar växelkurserna från dictionaryn rates och värdet på nyckeln target_currency och sparar det i variabeln rate
                print(f"Historical rate from USD to {taget_currency} on {date_str}: {rate}") # date_str: date konverteras till date_str högre upp med date.strftime("%Y-%m-%d")
                break # Bryter loopen 

        elif choice == "6":
            while True:
                try:
                    days = int(input("Enter how many days from todays date to look back on: "))
                    # Kontrollerar om antalet dagar är mer än 0
                    if days <= 0:
                        print("Plese enter a positive number.")
                        continue
                # Fångar om användaren skriver in något som inte är ett nummer
                except ValueError:
                    print("Please enter a valid number.")
                    continue
                break
    
            while True:
                currency = input("Enter the 3-letter currency code you want to see historical rate on: ").upper().strip()
                try:
                    # Anropar list_historical_rates_for_currency, sparar svaret i historical_rates_list
                    # list_historical_rates_for_currency returnerar en lista av tuples
                    # currency=currency, days=days: namngivna argument, säger vilken parameter varje värde ska gå till
                    # Variablerna currency och days skickas till funktionens parameter med samma namn
                    historical_rates_list = currency_handler.list_historical_rates_for_currency(currency=currency, days=days)
                except errors.FetchingDataError:
                    print("Error fetching historical data. Please try again later.")
                except KeyError:
                    print("Invalid currency code. Please try again.")
                    continue
                break

            print(f"\nHistorical rates from USD to {currency} for the last {days} days: ")
            # for-loop för att iterera (gå igenom) historical_rates_list och skriva ut varje tupel i två variabler
            # Första värdet sparas i variabeln date_str, andra värdet sparas i variabeln rate
            for date_str, rate in historical_rates_list:
                print(f"{date_str}: {rate}")

        elif choice == "7":
            print("Thank you for using the Currency Converter. Goodbye!")
            break # Bryter loopen och avslutar programmet

        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
