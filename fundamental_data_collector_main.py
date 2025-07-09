import json
import requests
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import logging # Import modul logging

# --- Konfigurasi Logging ---
# Mengatur logging untuk melacak aktivitas dan kesalahan
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.FileHandler("fundamental_data_collector.log"), # Simpan log ke file
                        logging.StreamHandler() # Tampilkan log di konsol
                    ])

# Muat variabel lingkungan dari file .env
load_dotenv()

# --- Informasi Skrip ---
__version__ = "1.1.1"  # Versi Mayor.Minor.Patch (Diperbarui untuk mengaktifkan semua contoh aset)
__author__ = "Gemini AI"
__date__ = "July 2025"

# --- Konfigurasi API (Diambil dari variabel lingkungan) ---
# Pastikan Anda memiliki file .env di direktori root proyek Anda
# dengan kunci API yang didefinisikan seperti:
# ALPHA_VANTAGE_API_KEY=YOUR_ALPHA_VANTAGE_API_KEY
# COINGECKO_API_KEY=YOUR_COINGECKO_API_KEY
# NEWS_API_KEY=YOUR_NEWS_API_KEY
API_KEYS = {
    "ALPHA_VANTAGE": os.getenv("ALPHA_VANTAGE_API_KEY"),
    "COINGECKO": os.getenv("COINGECKO_API_KEY"),
    "NEWS_API": os.getenv("NEWS_API_KEY"),
    # Tambahkan kunci API untuk penyedia data lain sesuai kebutuhan
}

BASE_URLS = {
    "ALPHA_VANTAGE": "https://www.alphavantage.co/query",
    "COINGECKO_API": "https://api.coingecko.com/api/v3",
    "NEWS_API": "https://newsapi.org/v2",
}

# Direktori untuk menyimpan data yang dikumpulkan
DATA_OUTPUT_DIR = "collected_fundamental_data"
if not os.path.exists(DATA_OUTPUT_DIR):
    os.makedirs(DATA_OUTPUT_DIR)
    logging.info(f"Direktori '{DATA_OUTPUT_DIR}' dibuat.")

def fetch_data_from_api(url, params):
    """
    Fungsi pembantu untuk mengambil data dari API eksternal.
    Menangani kesalahan dasar dan mengembalikan respons JSON.
    """
    try:
        response = requests.get(url, params=params, timeout=10) # Tambahkan timeout
        response.raise_for_status()  # Akan memunculkan kesalahan untuk kode status HTTP yang buruk (4xx atau 5xx)
        logging.info(f"Berhasil mengambil data dari: {url}")
        return response.json()
    except requests.exceptions.Timeout:
        logging.error(f"Timeout saat mengambil data dari {url}")
        return None
    except requests.exceptions.RequestException as e:
        logging.error(f"Error saat mengambil data dari {url}: {e}")
        return None

def collect_stock_fundamental_data(symbol):
    """
    Mengumpulkan data fundamental untuk saham tertentu.
    Contoh menggunakan Alpha Vantage (membutuhkan kunci API).
    """
    logging.info(f"Mengumpulkan data fundamental saham untuk {symbol}...")
    stock_data = {}

    # Laporan Keuangan (Income Statement, Balance Sheet, Cash Flow)
    params_income = {
        "function": "INCOME_STATEMENT",
        "symbol": symbol,
        "apikey": API_KEYS["ALPHA_VANTAGE"]
    }
    income_statement = fetch_data_from_api(BASE_URLS["ALPHA_VANTAGE"], params_income)
    if income_statement and "annualReports" in income_statement:
        stock_data["income_statement_annual"] = income_statement["annualReports"]
        logging.info(f"  - Laporan Laba Rugi Ditemukan untuk {symbol}.")
    else:
        logging.warning(f"  - Laporan Laba Rugi tidak ditemukan atau ada masalah API untuk {symbol}.")

    params_balance = {
        "function": "BALANCE_SHEET",
        "symbol": symbol,
        "apikey": API_KEYS["ALPHA_VANTAGE"]
    }
    balance_sheet = fetch_data_from_api(BASE_URLS["ALPHA_VANTAGE"], params_balance)
    if balance_sheet and "annualReports" in balance_sheet:
        stock_data["balance_sheet_annual"] = balance_sheet["annualReports"]
        logging.info(f"  - Neraca Ditemukan untuk {symbol}.")
    else:
        logging.warning(f"  - Neraca tidak ditemukan atau ada masalah API untuk {symbol}.")

    params_cashflow = {
        "function": "CASH_FLOW",
        "symbol": symbol,
        "apikey": API_KEYS["ALPHA_VANTAGE"]
    }
    cash_flow = fetch_data_from_api(BASE_URLS["ALPHA_VANTAGE"], params_cashflow)
    if cash_flow and "annualReports" in cash_flow:
        stock_data["cash_flow_annual"] = cash_flow["annualReports"]
        logging.info(f"  - Laporan Arus Kas Ditemukan untuk {symbol}.")
    else:
        logging.warning(f"  - Laporan Arus Kas tidak ditemukan atau ada masalah API untuk {symbol}.")

    # Rasio Keuangan (P/E, EPS, Debt-to-Equity, dll.)
    params_overview = {
        "function": "OVERVIEW",
        "symbol": symbol,
        "apikey": API_KEYS["ALPHA_VANTAGE"]
    }
    company_overview = fetch_data_from_api(BASE_URLS["ALPHA_VANTAGE"], params_overview)
    if company_overview:
        stock_data["company_overview"] = company_overview
        logging.info(f"  - Gambaran Umum Perusahaan/Rasio Ditemukan untuk {symbol}.")
    else:
        logging.warning(f"  - Gambaran Umum Perusahaan/Rasio tidak ditemukan atau ada masalah API untuk {symbol}.")

    return stock_data

def collect_forex_fundamental_data(currency_pair):
    """
    Mengumpulkan data fundamental untuk pasangan mata uang.
    Ini lebih tentang data makroekonomi dan berita.
    """
    logging.info(f"Mengumpulkan data fundamental forex untuk {currency_pair}...")
    forex_data = {}
    # Implementasi API nyata untuk data makroekonomi dan kalender ekonomi akan sangat bervariasi.
    # Ini adalah placeholder konseptual.
    forex_data["economic_calendar_notes"] = "Data kalender ekonomi biasanya membutuhkan API khusus atau scraping."
    forex_data["central_bank_policy_notes"] = "Analisis kebijakan bank sentral biasanya melibatkan pemrosesan teks dari pernyataan."
    logging.info(f"  - Data forex konseptual dikumpulkan untuk {currency_pair}.")
    return forex_data

def collect_crypto_fundamental_data(coin_id):
    """
    Mengumpulkan data fundamental untuk mata uang kripto.
    Menggunakan CoinGecko API.
    """
    logging.info(f"Mengumpulkan data fundamental kripto untuk {coin_id}...")
    crypto_data = {}

    # Data Koin (deskripsi, tautan, kategori)
    params_coin_info = {
        "localization": "false",
        "x_cg_demo_api_key": API_KEYS["COINGECKO"]
    }
    coin_info = fetch_data_from_api(f"{BASE_URLS['COINGECKO_API']}/coins/{coin_id}", params_coin_info)
    if coin_info:
        crypto_data["coin_info"] = {
            "name": coin_info.get("name"),
            "symbol": coin_info.get("symbol"),
            "description": coin_info.get("description", {}).get("en"),
            "links": coin_info.get("links")
        }
        logging.info(f"  - Info Koin Ditemukan untuk {coin_id}.")
    else:
        logging.warning(f"  - Info Koin tidak ditemukan atau ada masalah API untuk {coin_id}.")

    # Data pasar historis (harga, kapitalisasi pasar, volume)
    params_market_chart = {
        "vs_currency": "usd",
        "days": "30",
        "interval": "daily",
        "x_cg_demo_api_key": API_KEYS["COINGECKO"]
    }
    market_chart = fetch_data_from_api(f"{BASE_URLS['COINGECKO_API']}/coins/{coin_id}/market_chart", params_market_chart)
    if market_chart:
        crypto_data["market_data_30_days"] = {
            "prices": market_chart.get("prices"),
            "market_caps": market_chart.get("market_caps"),
            "total_volumes": market_chart.get("total_volumes")
        }
        logging.info(f"  - Data Pasar Historis Ditemukan untuk {coin_id}.")
    else:
        logging.warning(f"  - Data Pasar Historis tidak ditemukan atau ada masalah API untuk {coin_id}.")

    # Data Komunitas (GitHub, Reddit, Twitter)
    if coin_info: # Gunakan kembali coin_info yang sudah diambil
        crypto_data["community_data"] = {
            "github_stars": coin_info.get("developer_data", {}).get("stars"),
            "reddit_subscribers": coin_info.get("community_data", {}).get("reddit_subscribers"),
            "twitter_followers": coin_info.get("community_data", {}).get("twitter_followers")
        }
        logging.info(f"  - Data Komunitas Ditemukan untuk {coin_id}.")
    else:
        logging.warning(f"  - Data Komunitas tidak tersedia karena info koin tidak ditemukan untuk {coin_id}.")

    return crypto_data

def collect_commodity_fundamental_data(commodity_name):
    """
    Mengumpulkan data fundamental untuk komoditas.
    Ini bisa mencakup laporan pasokan/permintaan, data inventaris, faktor geopolitik.
    """
    logging.info(f"Mengumpulkan data fundamental komoditas untuk {commodity_name}...")
    commodity_data = {}
    # Implementasi API nyata untuk data komoditas akan sangat bervariasi.
    # Ini adalah placeholder konseptual.
    commodity_data["supply_demand_notes"] = f"Data pasokan/permintaan untuk {commodity_name} seringkali membutuhkan API khusus atau parsing dokumen."
    commodity_data["geopolitical_weather_notes"] = "Faktor geopolitik/cuaca membutuhkan pemrosesan berita dan data cuaca."
    logging.info(f"  - Data komoditas konseptual dikumpulkan untuk {commodity_name}.")
    return commodity_data

def collect_index_fundamental_data(index_symbol):
    """
    Mengumpulkan data fundamental untuk indeks pasar.
    Ini melibatkan konstituen indeks, data makroekonomi, dan sentimen pasar.
    """
    logging.info(f"Mengumpulkan data fundamental indeks untuk {index_symbol}...")
    index_data = {}
    # Implementasi API nyata untuk data indeks akan sangat bervariasi.
    # Ini adalah placeholder konseptual.
    index_data["constituents_notes"] = "Daftar konstituen indeks dan bobotnya seringkali tersedia dari penyedia data indeks."
    index_data["macroeconomic_notes"] = "Data makroekonomi untuk indeks dapat diambil dari sumber yang sama dengan forex."
    logging.info(f"  - Data indeks konseptual dikumpulkan untuk {index_symbol}.")
    return index_data

def collect_news_and_sentiment(query, days_back=7):
    """
    Mengumpulkan berita dan sentimen terkait query.
    Menggunakan NewsAPI (membutuhkan kunci API).
    """
    logging.info(f"Mengumpulkan berita dan sentimen untuk '{query}'...")
    news_data = []
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')

    params = {
        "q": query,
        "language": "en", # Anda bisa mengubah ini ke 'id' untuk bahasa Indonesia
        "from": start_date,
        "to": end_date,
        "sortBy": "relevancy",
        "apiKey": API_KEYS["NEWS_API"]
    }
    news_response = fetch_data_from_api(f"{BASE_URLS['NEWS_API']}/everything", params)

    if news_response and "articles" in news_response:
        for article in news_response["articles"][:10]: # Ambil 10 artikel teratas
            news_data.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "source": article.get("source", {}).get("name"),
                "url": article.get("url"),
                "publishedAt": article.get("publishedAt")
            })
        logging.info(f"  - {len(news_data)} artikel berita ditemukan untuk '{query}'.")
    else:
        logging.warning(f"  - Tidak ada berita ditemukan atau terjadi kesalahan API untuk '{query}'.")

    # Analisis Sentimen (membutuhkan model NLP terpisah)
    sentiment_analysis_note = "Analisis sentimen pada teks berita membutuhkan model NLP terpisah."

    return {"news": news_data, "sentiment_note": sentiment_analysis_note}

def get_fundamental_data(asset_type, identifier):
    """
    Fungsi utama untuk mengumpulkan data fundamental berdasarkan jenis aset.
    Mengembalikan data dalam format JSON string.
    """
    all_fundamental_data = {
        "asset_type": asset_type,
        "identifier": identifier,
        "collected_at": datetime.now().isoformat(),
        "data": {}
    }

    try:
        if asset_type.lower() == "stock":
            data = collect_stock_fundamental_data(identifier)
            all_fundamental_data["data"]["stock_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(identifier)
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        elif asset_type.lower() == "forex":
            data = collect_forex_fundamental_data(identifier)
            all_fundamental_data["data"]["forex_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(f"{identifier} currency", days_back=3)
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        elif asset_type.lower() == "crypto":
            data = collect_crypto_fundamental_data(identifier)
            all_fundamental_data["data"]["crypto_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(identifier)
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        elif asset_type.lower() == "commodity":
            data = collect_commodity_fundamental_data(identifier)
            all_fundamental_data["data"]["commodity_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(identifier)
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        elif asset_type.lower() == "index":
            data = collect_index_fundamental_data(identifier)
            all_fundamental_data["data"]["index_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(f"{identifier} index")
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        else:
            logging.error(f"Jenis aset tidak didukung: {asset_type}")
            return json.dumps({"error": "Jenis aset tidak didukung."})
    except Exception as e:
        logging.critical(f"Kesalahan fatal saat mengumpulkan data untuk {identifier} ({asset_type}): {e}", exc_info=True)
        return json.dumps({"error": f"Kesalahan fatal saat mengumpulkan data: {e}"})

    # Konversi data yang dikumpulkan ke string JSON
    return json.dumps(all_fundamental_data, indent=2)

def save_data_to_json_file(data_json_string, asset_type, identifier):
    """
    Menyimpan string JSON data fundamental ke file di direktori output.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{asset_type}_{identifier}_{timestamp}.json".replace(" ", "_").replace("/", "-")
    filepath = os.path.join(DATA_OUTPUT_DIR, filename)

    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(data_json_string)
        logging.info(f"Data fundamental untuk {identifier} ({asset_type}) berhasil disimpan ke: {filepath}")
        return filepath
    except IOError as e:
        logging.error(f"Gagal menyimpan data ke file {filepath}: {e}")
        return None

# --- Contoh Penggunaan ---
if __name__ == "__main__":
    logging.info(f"Menjalankan Skrip Pengumpul Data Fundamental (Versi: {__version__})")
    logging.info(f"Penulis: {__author__}")
    logging.info(f"Tanggal: {__date__}")
    logging.info("-" * 50)

    # --- Contoh Pengumpulan dan Penyimpanan ---

    # Contoh untuk Kripto
    # Pastikan Anda telah memasukkan kunci API CoinGecko yang valid di file .env
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Kripto ---")
    crypto_id = "bitcoin"
    crypto_json_data = get_fundamental_data("crypto", crypto_id)
    if crypto_json_data:
        save_data_to_json_file(crypto_json_data, "crypto", crypto_id)
    else:
        logging.error(f"Gagal mengumpulkan data untuk kripto: {crypto_id}")

    # Contoh untuk Saham
    # Pastikan Anda telah memasukkan kunci API Alpha Vantage yang valid di file .env
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Saham ---")
    stock_symbol = "IBM"
    stock_json_data = get_fundamental_data("stock", stock_symbol)
    if stock_json_data:
        save_data_to_json_file(stock_json_data, "stock", stock_symbol)
    else:
        logging.error(f"Gagal mengumpulkan data untuk saham: {stock_symbol}")

    # Contoh untuk Forex
    # Data forex konseptual, API nyata sulit ditemukan untuk tingkat gratis
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Forex ---")
    forex_pair = "EURUSD"
    forex_json_data = get_fundamental_data("forex", forex_pair)
    if forex_json_data:
        save_data_to_json_file(forex_json_data, "forex", forex_pair)
    else:
        logging.error(f"Gagal mengumpulkan data untuk forex: {forex_pair}")

    # Contoh untuk Komoditas
    # Data komoditas konseptual, API nyata sulit ditemukan untuk tingkat gratis
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Komoditas ---")
    commodity_name = "Crude Oil"
    commodity_json_data = get_fundamental_data("commodity", commodity_name)
    if commodity_json_data:
        save_data_to_json_file(commodity_json_data, "commodity", commodity_name)
    else:
        logging.error(f"Gagal mengumpulkan data untuk komoditas: {commodity_name}")

    # Contoh untuk Indeks
    # Data indeks konseptual, API nyata sulit ditemukan untuk tingkat gratis
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Indeks ---")
    index_symbol = "SPY" # SPY adalah ETF yang melacak S&P 500
    index_json_data = get_fundamental_data("index", index_symbol)
    if index_json_data:
        save_data_to_json_file(index_json_data, "index", index_symbol)
    else:
        logging.error(f"Gagal mengumpulkan data untuk indeks: {index_symbol}")

    logging.info("\n------------------------------------------------------------------")
    logging.info("CATATAN PENTING:")
    logging.info("1. Kunci API sekarang dimuat dari file .env.")
    logging.info("   Pastikan Anda memiliki file bernama '.env' di direktori root proyek Anda")
    logging.info("   dengan kunci API yang didefinisikan seperti:")
    logging.info("   ALPHA_VANTAGE_API_KEY=YOUR_ALPHA_VANTAGE_API_KEY")
    logging.info("   COINGECKO_API_KEY=YOUR_COINGECKO_API_KEY")
    logging.info("   NEWS_API_KEY=YOUR_NEWS_API_KEY")
    logging.info("2. Pustaka 'requests', 'pandas', dan 'python-dotenv' harus diinstal (pip install requests pandas python-dotenv).")
    logging.info("3. Data yang dikumpulkan akan disimpan di direktori './collected_fundamental_data/'.")
    logging.info("4. Log aktivitas akan dicatat ke konsol dan file 'fundamental_data_collector.log'.")
    logging.info("5. Beberapa data (misalnya, kalender ekonomi, laporan pasokan komoditas) mungkin memerlukan API berbayar atau scraping web yang lebih canggih.")
    logging.info("6. Output JSON dari file dapat disalin dan ditempelkan ke aplikasi React 'Analis Fundamental Gemini' Anda untuk dianalisis.")
    logging.info("7. Jangan lupa menambahkan '.env' dan 'collected_fundamental_data/' ke file .gitignore Anda jika menggunakan kontrol versi.")
    logging.info("------------------------------------------------------------------")
