import requests
import os
import logging

# Konfigurasi Logging untuk modul ini
logger = logging.getLogger(__name__)

def collect_stock_fundamental_data(symbol, api_keys, base_urls):
    """
    Mengumpulkan data fundamental untuk saham tertentu.
    Contoh menggunakan Alpha Vantage (membutuhkan kunci API).
    """
    logger.info(f"Mengumpulkan data fundamental saham untuk {symbol}...")
    stock_data = {}

    def fetch_data_from_api_local(url, params):
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            logger.info(f"Berhasil mengambil data dari: {url}")
            return response.json()
        except requests.exceptions.Timeout:
            logger.error(f"Timeout saat mengambil data dari {url}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Error saat mengambil data dari {url}: {e}")
            return None

    # Laporan Keuangan (Income Statement, Balance Sheet, Cash Flow)
    params_income = {
        "function": "INCOME_STATEMENT",
        "symbol": symbol,
        "apikey": api_keys["ALPHA_VANTAGE"]
    }
    income_statement = fetch_data_from_api_local(base_urls["ALPHA_VANTAGE"], params_income)
    if income_statement and "annualReports" in income_statement:
        stock_data["income_statement_annual"] = income_statement["annualReports"]
        logger.info(f"  - Laporan Laba Rugi Ditemukan untuk {symbol}.")
    else:
        logger.warning(f"  - Laporan Laba Rugi tidak ditemukan atau ada masalah API untuk {symbol}.")

    params_balance = {
        "function": "BALANCE_SHEET",
        "symbol": symbol,
        "apikey": api_keys["ALPHA_VANTAGE"]
    }
    balance_sheet = fetch_data_from_api_local(base_urls["ALPHA_VANTAGE"], params_balance)
    if balance_sheet and "annualReports" in balance_sheet:
        stock_data["balance_sheet_annual"] = balance_sheet["annualReports"]
        logger.info(f"  - Neraca Ditemukan untuk {symbol}.")
    else:
        logger.warning(f"  - Neraca tidak ditemukan atau ada masalah API untuk {symbol}.")

    params_cashflow = {
        "function": "CASH_FLOW",
        "symbol": symbol,
        "apikey": api_keys["ALPHA_VANTAGE"]
    }
    cash_flow = fetch_data_from_api_local(base_urls["ALPHA_VANTAGE"], params_cashflow)
    if cash_flow and "annualReports" in cash_flow:
        stock_data["cash_flow_annual"] = cash_flow["annualReports"]
        logger.info(f"  - Laporan Arus Kas Ditemukan untuk {symbol}.")
    else:
        logger.warning(f"  - Laporan Arus Kas tidak ditemukan atau ada masalah API untuk {symbol}.")

    # Rasio Keuangan (P/E, EPS, Debt-to-Equity, dll.)
    params_overview = {
        "function": "OVERVIEW",
        "symbol": symbol,
        "apikey": api_keys["ALPHA_VANTAGE"]
    }
    company_overview = fetch_data_from_api_local(base_urls["ALPHA_VANTAGE"], params_overview)
    if company_overview:
        stock_data["company_overview"] = company_overview
        logger.info(f"  - Gambaran Umum Perusahaan/Rasio Ditemukan untuk {symbol}.")
    else:
        logger.warning(f"  - Gambaran Umum Perusahaan/Rasio tidak ditemukan atau ada masalah API untuk {symbol}.")

    return stock_data

if __name__ == "__main__":
    # Contoh penggunaan langsung modul ini untuk pengujian
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    from dotenv import load_dotenv
    load_dotenv()

    # Pastikan Anda telah memasukkan kunci API Alpha Vantage yang valid di file .env
    test_api_keys = {
        "ALPHA_VANTAGE": os.getenv("ALPHA_VANTAGE_API_KEY")
    }
    test_base_urls = {
        "ALPHA_VANTAGE": "https://www.alphavantage.co/query"
    }

    stock_data_example = collect_stock_fundamental_data("IBM", test_api_keys, test_base_urls)
    print(json.dumps(stock_data_example, indent=2))
