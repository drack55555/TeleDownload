import os
import time
import asyncio
import inspect
from telethon import TelegramClient, utils
from FastTelethonhelper.FastTelethon import ParallelTransferrer
from dotenv import load_dotenv

# Load credentials from .env file
load_dotenv()

API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
PHONE_NUMBER = os.getenv('PHONE_NUMBER')
CHANNEL_ID = os.getenv('CHANNEL_ID') 

DOWNLOAD_FOLDER = 'downloads'

async def main():
    if not API_ID or not API_HASH:
        print("Please configure API_ID and API_HASH in your .env file or manually in the script.")
        return
        
    try:
        api_id_int = int(API_ID)
    except ValueError:
        print("API_ID must be an integer.")
        return

    # Initialize Telegram Client
    # 'session_downloader' is the name of the session file that will be created
    client = TelegramClient('session_downloader', api_id_int, API_HASH)
    
    # Start the client using the phone number
    await client.start(phone=PHONE_NUMBER)
    print("Successfully connected to Telegram!")

    if not os.path.exists(DOWNLOAD_FOLDER):
        os.makedirs(DOWNLOAD_FOLDER)

    print(f"Fetching messages from {CHANNEL_ID}...")
    
    try:
        # Determine if CHANNEL_ID is an integer ID or a string (username/invite link)
        try:
            entity = int(CHANNEL_ID)
        except ValueError:
            entity = CHANNEL_ID
            
        # First pass: Scan all messages to count files and calculate sizes
        print("Scanning channel for media. This might take a moment...")
        messages_with_media = []
        total_size = 0
        video_count = 0
        other_files_count = 0

        async for message in client.iter_messages(entity):
            # The .file property in Telethon provides an easy way to access media info
            if message.file:
                messages_with_media.append(message)
                
                # Add to total size
                if message.file.size:
                    total_size += message.file.size

                # Reconcile counts
                if message.video:
                    video_count += 1
                else:
                    other_files_count += 1

        total_size_mb = total_size / (1024 * 1024)
        
        print("\n--- Scan Complete ---")
        print(f"Total media files found: {video_count + other_files_count}")
        print(f"  - Videos: {video_count}")
        print(f"  - Other media (photos, documents, audio, etc.): {other_files_count}")
        print(f"Estimated total size: {total_size_mb:.2f} MB")

        if not messages_with_media:
            print("No media found to download.")
            return

        choice = input("\nDo you want to proceed with downloading? (y/n): ").strip().lower()
        if choice != 'y':
            print("Download cancelled.")
            return

        print("\nStarting downloads...")
        
        total_files = len(messages_with_media)
        files_completed = 0
        global_bytes_completed = 0

        # We process messages from oldest to newest if you want chronological grouping,
        # but iter_messages fetches newest to oldest by default.
        # Let's just download them in the order we found them (newest to oldest).
        for message in messages_with_media:
            # Determine filename
            filename = message.file.name
            if not filename:
                ext = message.file.ext or ".bin"
                filename = f"media_{message.id}{ext}"
                
            file_path = os.path.join(DOWNLOAD_FOLDER, filename)
            expected_size = message.document.size if message.document else (message.file.size if message.file else 0)

            # Check if file already downloaded
            if os.path.exists(file_path):
                if os.path.getsize(file_path) == expected_size and expected_size > 0:
                    print(f"\n[{message.id}] File {filename} already downloaded. Skipping.")
                    files_completed += 1
                    global_bytes_completed += expected_size
                    continue

            # Print short message text if available
            if message.text:
                preview = message.text.replace('\n', ' ')[:50]
                print(f"[{message.id}] {preview}...")
            
            start_time = time.time()
            last_printed_time = 0  # To prevent printing too fast and causing flicker

            async def progress_callback(current, total):
                nonlocal last_printed_time
                now = time.time()
                
                # Update console only every 0.5s or if it's the final update
                if now - last_printed_time > 0.5 or current == total:
                    last_printed_time = now
                    elapsed_time = now - start_time
                    speed = current / elapsed_time if elapsed_time > 0 else 0
                    
                    # Convert speed to MB/s or KB/s
                    if speed > 1024 * 1024:
                        speed_str = f"{speed / (1024 * 1024):.2f} MB/s"
                    else:
                        speed_str = f"{speed / 1024:.2f} KB/s"
                    
                    global_current = global_bytes_completed + current
                    global_left_mb = max((total_size - global_current) / (1024*1024), 0)
                    global_status = f"[Files: {files_completed}/{total_files} | Left: {global_left_mb:.2f} MB]"
                    
                    if total:
                        # Estimate remaining time
                        remaining_bytes = total - current
                        eta_seconds = remaining_bytes / speed if speed > 0 else 0
                        # format ETA
                        m, s = divmod(int(eta_seconds), 60)
                        h, m = divmod(m, 60)
                        eta_str = f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"
                        
                        percent = current * 100 / total
                        downloaded_mb = current / (1024*1024)
                        total_mb = total / (1024*1024)
                        
                        print(f"{global_status} [{message.id}] {percent:.1f}% ({downloaded_mb:.2f}/{total_mb:.2f} MB) | Speed: {speed_str} | ETA: {eta_str}", end='\r')
                    else:
                        downloaded_mb = current / (1024*1024)
                        print(f"{global_status} [{message.id}] {downloaded_mb:.2f} MB downloaded | Speed: {speed_str}", end='\r')
            
            print(f"[{message.id}] Downloading media...")
            
            # Use ParallelTransferrer to download heavy files concurrently with max settings
            try:
                # FastTlelthon expects `.size` attribute to exist. Documents (Videos/Files) have it.
                if message.document:
                    with open(file_path, "wb") as out_file:
                        dc_id, location = utils.get_input_location(message.document)
                        downloader = ParallelTransferrer(client, dc_id)
                        
                        # FORCE 20 connections and maximum 1MB chunks for fastest 5G speed
                        downloaded = downloader.download(
                            file=location,
                            file_size=expected_size,
                            part_size_kb=1024,
                            connection_count=20
                        )
                        async for chunk in downloaded:
                            out_file.write(chunk)
                            if progress_callback:
                                r = progress_callback(out_file.tell(), expected_size)
                                if inspect.isawaitable(r):
                                    await r
                else:
                    # For Photos and other tiny media, normal single-thread download is fast enough
                    await client.download_media(message, file=file_path, progress_callback=progress_callback)
                    
                # Overwrite the progress line and add a newline
                print(f"\n[{message.id}] Saved media to {file_path}")
                files_completed += 1
                global_bytes_completed += expected_size
            except Exception as e:
                print(f"\n[{message.id}] Error downloading {filename}: {e}")
                # Remove partial file if it failed
                if os.path.exists(file_path):
                    os.remove(file_path)
                
    except Exception as e:
        print(f"An error occurred while fetching messages: {e}")
        
    finally:
        await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
