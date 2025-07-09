import requests
import os
import logging
import json # Import json untuk contoh penggunaan

# Konfigurasi Logging untuk modul ini
logger = logging.getLogger(__name__)

def collect_crypto_fundamental_data(coin_id, api_keys, base_urls):
    """
    Mengumpulkan data fundamental untuk mata uang kripto.
    Menggunakan CoinGecko API.
    """
    logger.info(f"Mengumpulkan data fundamental kripto untuk {coin_id}...")
    crypto_data = {}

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

    # Data Koin (deskripsi, tautan, kategori)
    params_coin_info = {
        "localization": "false",
        "x_cg_demo_api_key": api_keys["COINGECKO"]
    }
    coin_info = fetch_data_from_api_local(f"{base_urls['COINGECKO_API']}/coins/{coin_id}", params_coin_info)
    if coin_info:
        crypto_data["coin_info"] = {
            "name": coin_info.get("name"),
            "symbol": coin_info.get("symbol"),
            "description": coin_info.get("description", {}).get("en"),
            "links": coin_info.get("links")
        }
        logger.info(f"  - Info Koin Ditemukan untuk {coin_id}.")
    else:
        logger.warning(f"  - Info Koin tidak ditemukan atau ada masalah API untuk {coin_id}.")

    # Data pasar historis (harga, kapitalisasi pasar, volume)
    params_market_chart = {
        "vs_currency": "usd",
        "days": "30",
        "interval": "daily",
        "x_cg_demo_api_key": api_keys["COINGECKO"]
    }
    market_chart = fetch_data_from_api_local(f"{base_urls['COINGECKO_API']}/coins/{coin_id}/market_chart", params_market_chart)
    if market_chart:
        crypto_data["market_data_30_days"] = {
            "prices": market_chart.get("prices"),
            "market_caps": market_chart.get("market_caps"),
            "total_volumes": market_chart.get("total_volumes")
        }
        logger.info(f"  - Data Pasar Historis Ditemukan untuk {coin_id}.")
    else:
        logger.warning(f"  - Data Pasar Historis tidak ditemukan atau ada masalah API untuk {coin_id}.")

    # Data Komunitas (GitHub, Reddit, Twitter)
    if coin_info: # Gunakan kembali coin_info yang sudah diambil
        crypto_data["community_data"] = {
            "github_stars": coin_info.get("developer_data", {}).get("stars"),
            "reddit_subscribers": coin_info.get("community_data", {}).get("reddit_subscribers"),
            "twitter_followers": coin_info.get("community_data", {}).get("twitter_followers")
        }
        logger.info(f"  - Data Komunitas Ditemukan untuk {coin_id}.")
    else:
        logger.warning(f"  - Data Komunitas tidak tersedia karena info koin tidak ditemukan untuk {coin_id}.")

    return crypto_data

if __name__ == "__main__":
    # Contoh penggunaan langsung modul ini untuk pengujian
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    from dotenv import load_dotenv
    load_dotenv()

    # Pastikan Anda telah memasukkan kunci API CoinGecko yang valid di file .env
    test_api_keys = {
        "COINGECKO": os.getenv("COINGECKO_API_KEY")
    }
    test_base_urls = {
        "COINGECKO_API": "https://api.coingecko.com/api/v3"
    }

    crypto_data_example = collect_crypto_fundamental_data("bitcoin", test_api_keys, test_base_urls)
    print(json.dumps(crypto_data_example, indent=2))
