# TeleDownload ⚡️

A high-performance Python script for dumping media (Videos, Photos, Documents, Audio) natively from any Telegram Channel or Group directly to a local directory. Built around **Telethon**, optimized with **cryptg** encryption offloading, and empowered with heavily-tuned chunking algorithms to utterly saturate your network bandwidth. 

If standard Telegram downloaders cap out at 1-3 MB/s for you, this script was crafted specifically to bypass those limitations and achieve full 5G/Gigabit parallelization.


## ⚙️ Prerequisites

You must have **Python 3.8+** installed.
To connect to the Telegram API, you will need your personal API keys. They take 30 seconds to generate and are free.
1. Log into your Telegram core: [https://my.telegram.org](https://my.telegram.org).
2. Go to **API development tools** and fill out the brief form to create an app.
3. You will receive an **`api_id`** (Numbers) and an **`api_hash`** (Letters/Numbers). Keep these secret.

## 🚀 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YourUsername/TeleDownload.git
   cd TeleDownload
   ```

2. **Install the dependencies:**
   ```bash
   pip install telethon python-dotenv cryptg FastTelethonhelper
   ```

3. **Configure Environment:**
   Rename `.env.example` to exactly `.env`. Open it and securely insert your variables:
   ```env
   API_ID=12345678                          # Your numeric API ID
   API_HASH=abcdef1234567890abcdef1234567890# Your API Hash
   PHONE_NUMBER=+12345678900                # Your Telegram Phone Number (with code)
   CHANNEL_ID=-1001234567890                # The Channel ID, Username, or Invite Link
   ```

## 🎮 Usage

Simply run the script via terminal.

```bash
python downloader.py
```

**First Run Architecture**: The script will initialize your account and you will receive a standard 5-digit login code via your Telegram App. Input this in the console. 
It creates a local `session_downloader.session` file, meaning you will *never need to log in again* unless you delete this file. 

The application begins an initial non-intrusive scan of the whole target channel history to tally the payload, outputs the total file count/size globally, then pauses to request human-confirmation (`y/n`) before orchestrating the massive file-dump.

---
### To Do / Contribution
Feel free to open issues or PRs if you want to help augment limits:
- Custom Date-Range boundaries for fetching.
- Argument Parsing for CLI overriding (e.g., `python downloader.py -c -10099992 -t video`).
