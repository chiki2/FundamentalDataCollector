import json
import requests
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import logging

# Impor modul pengumpul data spesifik
from stock_collector import collect_stock_fundamental_data
from crypto_collector import collect_crypto_fundamental_data
from forex_collector import collect_forex_fundamental_data
from commodity_collector import collect_commodity_fundamental_data
from index_collector import collect_index_fundamental_data

# --- Konfigurasi Logging ---
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.FileHandler("fundamental_data_collector.log"),
                        logging.StreamHandler()
                    ])

# Muat variabel lingkungan dari file .env
load_dotenv()

# --- Informasi Skrip ---
__version__ = "1.4.0"  # Versi Mayor.Minor.Patch (Diperbarui sebagai orkestrator penuh)
__author__ = "Gemini AI"
__date__ = "July 2025"

# --- Konfigurasi API (Diambil dari variabel lingkungan) ---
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
    # URL placeholder untuk API ekonomi/komoditas jika ditemukan yang gratis
    "ECONOMIC_DATA_API": "https://www.example.com/economic_api", # Contoh, perlu diganti
    "COMMODITY_DATA_API": "https://www.example.com/commodity_api" # Contoh, perlu diganti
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
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        logging.info(f"Berhasil mengambil data dari: {url}")
        return response.json()
    except requests.exceptions.Timeout:
        logging.error(f"Timeout saat mengambil data dari {url}")
        return None
    except requests.exceptions.RequestException as e:
        logging.error(f"Error saat mengambil data dari {url}: {e}")
        return None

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
            data = collect_stock_fundamental_data(identifier, API_KEYS, BASE_URLS)
            all_fundamental_data["data"]["stock_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(identifier)
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        elif asset_type.lower() == "forex":
            data = collect_forex_fundamental_data(identifier) # API_KEYS dan BASE_URLS tidak langsung diteruskan karena modul forex_collector mengelola API-nya sendiri
            all_fundamental_data["data"]["forex_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(f"{identifier} currency", days_back=3)
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        elif asset_type.lower() == "crypto":
            data = collect_crypto_fundamental_data(identifier, API_KEYS, BASE_URLS)
            all_fundamental_data["data"]["crypto_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(identifier)
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        elif asset_type.lower() == "commodity":
            data = collect_commodity_fundamental_data(identifier) # API_KEYS dan BASE_URLS tidak langsung diteruskan karena modul commodity_collector mengelola API-nya sendiri
            all_fundamental_data["data"]["commodity_fundamentals"] = data
            news_sentiment = collect_news_and_sentiment(identifier)
            all_fundamental_data["data"]["related_news_sentiment"] = news_sentiment
        elif asset_type.lower() == "index":
            data = collect_index_fundamental_data(identifier) # API_KEYS dan BASE_URLS tidak langsung diteruskan karena modul index_collector mengelola API-nya sendiri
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
    # Pastikan Anda telah memasukkan kunci API yang valid di file .env untuk API yang digunakan.

    # Contoh untuk Kripto
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Kripto ---")
    crypto_id = "bitcoin"
    crypto_json_data = get_fundamental_data("crypto", crypto_id)
    if crypto_json_data:
        save_data_to_json_file(crypto_json_data, "crypto", crypto_id)
    else:
        logging.error(f"Gagal mengumpulkan data untuk kripto: {crypto_id}")

    # Contoh untuk Saham
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Saham ---")
    stock_symbol = "IBM"
    stock_json_data = get_fundamental_data("stock", stock_symbol)
    if stock_json_data:
        save_data_to_json_file(stock_json_data, "stock", stock_symbol)
    else:
        logging.error(f"Gagal mengumpulkan data untuk saham: {stock_symbol}")

    # Contoh untuk Forex
    # CATATAN: Data di sini sebagian besar konseptual/simulasi karena API gratis yang komprehensif sulit ditemukan.
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Forex ---")
    forex_pair = "EURUSD"
    forex_json_data = get_fundamental_data("forex", forex_pair)
    if forex_json_data:
        save_data_to_json_file(forex_json_data, "forex", forex_pair)
    else:
        logging.error(f"Gagal mengumpulkan data untuk forex: {forex_pair}")

    # Contoh untuk Komoditas
    # CATATAN: Data di sini sebagian besar konseptual/simulasi karena API gratis yang komprehensif sulit ditemukan.
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Komoditas ---")
    commodity_name = "Crude Oil" # Atau "Gold", "Natural Gas"
    commodity_json_data = get_fundamental_data("commodity", commodity_name)
    if commodity_json_data:
        save_data_to_json_file(commodity_json_data, "commodity", commodity_name)
    else:
        logging.error(f"Gagal mengumpulkan data untuk komoditas: {commodity_name}")

    # Contoh untuk Indeks
    # CATATAN: Data di sini sebagian besar konseptual/simulasi karena API gratis yang komprehensif sulit ditemukan.
    logging.info("\n--- Mengumpulkan dan Menyimpan Data Indeks ---")
    index_symbol = "SPY" # SPY adalah ETF yang melacak S&P 500, atau "DAX", "Nikkei"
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
    logging.info("5. Untuk Forex, Komoditas, dan Indeks, data yang dikumpulkan saat ini sebagian besar bersifat konseptual/simulasi.")
    logging.info("   Mendapatkan data fundamental yang komprehensif dan gratis untuk jenis aset ini adalah tantangan.")
    logging.info("   Anda mungkin perlu mempertimbangkan API berbayar atau strategi web scraping yang ditargetkan untuk sumber-sumber resmi.")
    logging.info("6. Output JSON dari file dapat disalin dan ditempelkan ke aplikasi React 'Analis Fundamental Gemini' Anda untuk dianalisis.")
    logging.info("7. Jangan lupa menambahkan '.env' dan 'collected_fundamental_data/' ke file .gitignore Anda jika menggunakan kontrol versi.")
    logging.info("------------------------------------------------------------------")
