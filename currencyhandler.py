from typing import Any
from datetime import datetime, timedelta
import requests
import json
import errors
import time

class CurrencyHandler:
    # __init__: konstuktorn, körs automatiskt och gör att ett objekt får startvärden när det skapas
    def __init__(self, base_currency: str = "usd"): # Parametrar: namn i funktionsdefinitionen som tar emot värden
        """
        This constructor:
        1. Initializes instance variables for base currency, rates, and timestamp
        2. Attempts to fetch currency data using the fetch_currency_data method
        3. Stores the fetched data in instance variables if successful
        4. Prints an error message if fetching fails
        """
        # self: refererar till det aktuella objektet i en klass
        # rates och timestamp är None då de inte har något värde innan en har hämtat data
        self.base_currency = base_currency
        self.rates = None
        self.timestamp = None

        # try-except: låter en fånga och hantera fel utan att programmet kraschar
        # try: innehåller kod som kan gå fel, except körs om något fel inträffar istället för att programmet kraschar
        # Försöker att anropa fetch_currency_data
        try:
            self.fetch_currency = self.fetch_currency_data()
        except Exception as e: 
            print(f"Something went wrong: {e}")

    # -> dict[str, Any] = type hint, berättar vilken typ av värde funktionen förväntas returnera
    # -> = returnerar, dict[str, Any] = en dictionary med nycklar av typen str och värden av vilken typ som helst (any)
    def fetch_currency_data(self) -> dict[str, Any]:
        """
        Fetch the latest currency exchange rate data from the openexchangerates API

        This method:
        1. Makes an API request to fetch the latest exchange rates
        2. Parses the JSON response and extracts base currency, rates, and timestamp
        3. Stores the data in instance variables (self.base_currency, self.rates, self.timestamp)
        4. Saves the data to a JSON file called "currency_data.json"
        5. Returns a dictionary with the currency data
        6. Raises FetchingDataError if the HTTP request fails
        """

        app_id = "5b47b5451a22473896ed88c1d1e9247d" # Sparar API-nyckeln i variabeln app_id
        # Webbadressen som ska anropas
        # Den skrivs som f-sträng för att {app_id} ska ersättas med det faktiska värdet för app_id
        url = f"https://openexchangerates.org/api/latest.json?app_id={app_id}" 
        # Tells the API that they should return JSON
        headers = {
            "accept": "application/json"
        } 
        response = requests.get(url, headers=headers) # HTTP-anrop (GET-request) till URL:en, resultatet sparas i variabeln response 

        try:
            response.raise_for_status() # Kontrollerar HTTP-statuskoden
            currency_data_json = response.json() # Tar svaret från API:et och parsar json till en Python-dictionary
            self.base_currency = currency_data_json["base"] # Hämtar värdet för nyckeln "base" och sparar det som en instansvariabel
                                                            # self.base_currency = variabel, currency_data_json["base"] = hämtar värdet för nyckeln "base"
            self.rates = currency_data_json["rates"]
            self.timestamp = currency_data_json["timestamp"]
            # Skapar en json-fil som heter currency_data
            # dump = skriver ett Python-object till en json-fil
            with open("currency_data.json", "w") as file:
                json.dump(currency_data_json, file, indent=2, sort_keys=True) # indent = 2 i indentering, snyggt formaterat, sort_keys = sortera i bokstavsordning
            # Skapar en ny dictionary med base, rates och timestamp
            currency_data = {
                "base": self.base_currency,
                "rates": self.rates,
                "timestamp": self.timestamp
            }
            return currency_data # Returnerar den nya dictionaryn till det som anropar metoden
        except requests.exceptions.HTTPError: # Hanterar specifikt HTTP-fel
            raise errors.FetchingDataError("Error fetching data")
        except Exception as e: # Fångar alla andra fel som inte är HTTP, mer generellt
            print(f"Error processing currency data: {e}")

    # Parametrar: to_currency (str), amount (float), ska retunera en float
    def convert_from_usd(self, to_currency: str, amount: float) -> float:
        """
        This method:
        Converts a given amount from USD to another specified currency

        Args:
            to_currency: The 3-letter code of the currency to convert to
            amount: The amount in USD to be converted

        Returns:
            The converted amount in the specified currency.

        Raises:
            ValueError: If the currency code is invalid
            KeyError: If the amount is negative
        """
        # Deklarerar variabler
        self.to_currency = to_currency
        self.amount = amount
        
        # If-sats, kontrollerar om to_currency INTE finns i rates
        # I så fall, raise KeyError
        if to_currency not in self.rates:
            raise KeyError("Invalid currency code")
        # Kontrollerar om värdet på amount är större än 0
        # Om inte, raise ValueError
        if amount <= 0:
            raise ValueError("Invalid amount")
        # Hämtar växelkurserna och värdet för to_currency och sparar det i variabeln exchange_rate
        # Tex: to_currency = SEK, den hämtar då växelkursen för SEK
        exchange_rate = self.rates[to_currency]
        result = amount * exchange_rate # Resultatet räknas ut genom att multiplicera amount med exchange_rate
        return result # Returnerar resultatet till det som anropar metoden

    # Parametrar: from_currency (str), to_currency (str), amount (float) -> returnera float
    def convert_any_currency(
        self, from_currency: str, to_currency: str, amount: float
    ) -> float:
        """
        This method:
        Converts an amount from one currency to another using the latest exchange rates

        Args:
            from_currency: The 3-letter code of the currency to convert from
            to_currency: The 3-letter code of the currency to convert to
            amount: The amount to be converted

        Returns:
            The converted amount in the target currency

        Raises:
            KeyError: If the currency code is invalid
            ValueError: If the amount is negative
        """
        # Deklarerar variabler
        self.from_currency = from_currency
        self.to_currency = to_currency
        self.amount = amount

        # Kontrollerar om valutorna finns i rates
        if from_currency not in self.rates:
            raise KeyError("Invalid currency code")
        if to_currency not in self.rates:
            raise KeyError("Invalid currency code")
        # Kontrollerar att amount är större än 0
        if amount <= 0:
            raise ValueError("Invalid amount")
        exchange_rate = self.rates[to_currency] # Hämtar växelkurserna och värdet för to_currency och sparar det i variabeln exchange_rate
        result = amount * exchange_rate # Multiplicerar amount med exchange_rate och sparar det i variabeln result
        return result # Returnerar resultatet till det som anropar metoden

    # Parametrar: self -> returnera lista med strings
    def list_currencies(self) -> list[str]:
        """
        This method:
        List all available currencies in alphabetical order

        Returns:
            A sorted list of available currency codes
        """
        # sorted: inbyggd funktion för att sortera listor
        # Sorterar listan rates och sparar det i variabeln sorted_currencies
        # Returnerar sedan den listan till det som anropar funktionen
        sorted_currencies = sorted(self.rates)
        return sorted_currencies

    # Parametrar: self -> dictionary där nyckeln ska vara en str och värdet kan vara vilken datatyp som helst
    def load_currency_data(self) -> dict[str, Any]:
        """
        This method:
        1. Checks if a JSON file with saved currency data exists
        2. If it exists, it reads and parses the JSON data
        3. Checks the timestamp of the saved data
        4. If the data is older than one hour, calls fetch_currency_data to update it
        5. If the file is not found, calls fetch_currency_data

        Returns:
            A dictionary containing the loaded or fetched currency data
        """
        current_time = time.time() # Hämtar den aktuella tiden för att kunna se hur gammal datan är
        one_hour = 3600 # Skapar en variabel som heter one_hour, används  för att kontrollera om datan är äldre än en timme

        try:
            # Öppnar en json-fil som heter currency_data i läsläge ("r")
            # as file = ger den öppnade filen namnet file
            # with, as = säkerställer att filen stängs automatiskt när en är klar
            with open("currency_data.json", "r") as file: 
                currency_data_json = json.load(file) # Läser och parsar den filen och gör det till ett Python-objekt
                if current_time - currency_data_json["timestamp"] > one_hour: # Checks if the data is older than one hour 
                    currency_data_json = self.fetch_currency_data() # If the data is older than one hour, call fetch_currrency_data to update it
                return currency_data_json # Returnerar värdet från funktionen tillbaka till det som anropade den
        except FileNotFoundError: # Fångar FileNotFoundError
            return self.fetch_currency_data() # Anropar fetch_currency_data om filen inte finns för att skapa den

    # None skrivs för att tydligt visa att denna metod inte returnerar något
    def export_to_json(self) -> None:
        """
        This method:
        1. Convert the current currency data into a JSON-formatted string
        2. Write the JSON data to a file, including the current timestamp
        3. Handle potential errors that may occur during file writing

        Raises:
            IOError: If there's an error writing to the file, or a custom exception
        """

        # Skapar en dictionary som har keys base, rates, timestamp och tilldelar dem värdena från instansvariablerna
        exported_data = {
            "base": self.base_currency,
            "rates": self.rates,
            "timestamp": self.timestamp
            }
        
        try:
            with open("exported_data.json", "w") as file: # Öppnar/skapar ("w") en fil på datorn med namnet "exported_data.json"
                json.dump(exported_data, file, indent=2, sort_keys=True) # Skriver dictionaryn till den filen i json-format
        except IOError:
            raise IOError("There was an error writing the file")

    # Parametrar: self, date_str (str), base_currency (str) -> en dictionary med nycklar som ska vara strings och värdena kan vara vilken datatyp som helst
    def get_historical_rate(self, date_str: str, base_currency: str) -> dict[str, Any]:
        """
        This method:
        Gets the historical exchange rate for a specific date using one of the API-endpoints

        Args:
            date: Date in YYYY-MM-DD format
            base_currency: 3-letter currency code to fetch historical rates based on

        Returns:
            The historical exchange rates as a dictionary for a specific date

        Raise:
            FetchingDataError is there was an error fetching data
        """
        # Deklarerar variabler
        self.date = date_str
        self.base_currency = base_currency

        app_id = "5b47b5451a22473896ed88c1d1e9247d" # Sparar API-nyckeln i variabeln app_id
        # URL för API-anropet
        # Skrivs som en f-sträng för att värdena för date_str och app_id ska läggas in
        url = f"https://openexchangerates.org/api/historical/{date_str}.json?app_id={app_id}&base=USD" 
        # Tells the API that they should return JSON
        headers = {
            "accept": "application/json"
        }
        response = requests.get(url, headers=headers) # Svaret från API:et, sparas i variabeln response

        try:
            response.raise_for_status() # Kontrollerar HTTP-statuskoden
            historial_rate = response.json() # Responsen sparas i variabeln historical_rates
            return historial_rate # Returnerar historical_rate till det som anropar funktionen
        except errors.FetchingDataError:
            raise errors.FetchingDataError("Error fetching data")

        # if response.status_code == 200:
        #     historial_rate = response.json()
        #     return historial_rate
        # else:
        #     raise errors.FetchingDataError("Error fetching data")

    # Parametrar: self, currency (str), days (int) -> lista av tuples med två strängar
    # self = referens till objektet, currency = parameter som ska vara en str, days = parameter som måste vara en int
    # -> list[tuple[str, str]] = ska returnera en lista av tulper med två strängar
    def list_historical_rates_for_currency(
        self, currency: str, days: int
    ) -> list[tuple[str, str]]:
        """
        This method:
        Gets the trend of exchange rates for a currency over a specified number of days

        Args:
            currency: 3-letter currency code
            days: Number of days to look back

        Returns:
            A list of tuples, each containing a date and the corresponding rate for that date
        """
        # Deklarerar variabler
        self.currency = currency
        self.days = days

        # Hämtar dagens datum och tid och sparar det i variabeln today
        today = datetime.now()

        # Skapar en tom lista som ska fyllas med tuples
        list_historical_rates = []

        # For-loop för att gå tillbaka dagar
        # days_to_go_back är en variabel som kan heta vad som helst
        # range skapar en sekvens av tal från 0 upp till variabeln days (om days tex är 5 körs loopen 5 gånger)
        for days_to_go_back in range(days):
            date = today - timedelta(days=days_to_go_back) # Calculate the date by subtracting the value of days from todays date
            date_str = date.strftime("%Y-%m-%d") # Konverterar datetime-objektet till en textsträng

            historical_data = self.get_historical_rate(date_str, self.base_currency) # Anropar get_historial_rate
            rate = historical_data["rates"][currency]  # Hämtar växelkursen för en specifik valuta. Tex currency = SEK säger gå in i rates och hämta värdet för nyckeln SEK
            # Lägger till date_str och rate i listan, append = funktion för att lägga till nåt i slutet på en lista
            # Tuple använder paranteser, paranteserna (date_str, rate) gör att det blir en lista av tuples. En vanlig lista använder hakparanteser
            list_historical_rates.append((date_str, rate))
        return list_historical_rates #  Returnerar listan till det som anropar funktionen