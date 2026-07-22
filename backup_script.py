import os
import subprocess
import datetime
import shutil
import zipfile
import sys

# --- CONFIGURATION ---
# Note: AWS par shift karte waqt in paths ko Linux format (jaise /home/ubuntu/...) mein badal dena
NIFTY_DATA_DIR = r"F:\backup_aws_gdrive\nifty_data"
MCX_DATA_DIR = r"F:\backup_aws_gdrive\mcx_data"
BACKUP_DIR = r"F:\backup_aws_gdrive\temp_backups"

RCLONE_REMOTE = "datatransferdrive:MarketDataBackups"
RCLONE_PATH = r"C:\Users\vishal\AppData\Local\Microsoft\WinGet\Packages\Rclone.Rclone_Microsoft.Winget.Source_8wekyb3d8bbwe\rclone-v1.74.4-windows-amd64\rclone.exe"

def compress_folder_max(source_dir, output_filename):
    if not os.path.exists(source_dir):
        print(f"[ERROR] Directory nahi mili: {source_dir}")
        return None
    
    os.makedirs(BACKUP_DIR, exist_ok=True)
    archive_path = os.path.join(BACKUP_DIR, output_filename)
    
    try:
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zipf:
            for root, dirs, files in os.walk(source_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, source_dir)
                    zipf.write(file_path, arcname)
                    
        print(f"[SUCCESS] Ultra-compressed zip ready: {archive_path}")
        return archive_path
    except Exception as e:
        print(f"[ERROR] Compression fail: {e}")
        return None

def upload_and_cleanup(file_path, original_dir):
    if not file_path or not os.path.exists(file_path):
        return

    print(f"Uploading {file_path} to Google Drive...")
    upload_cmd = f'"{RCLONE_PATH}" copy "{file_path}" "{RCLONE_REMOTE}"'
    result = subprocess.run(upload_cmd, shell=True, capture_output=True, text=True)

    if result.returncode == 0:
        print("[SUCCESS] Google Drive par successfully upload ho gaya!")
        if os.path.exists(original_dir):
            try:
                shutil.rmtree(original_dir)
                print(f"[CLEANED] Original folder delete kar diya gaya: {original_dir}")
            except Exception as e:
                print(f"Error deleting original folder: {e}")
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"[CLEANED] Temporary zip file remove kar di gayi.")
        except Exception as e:
            print(f"Error deleting zip file: {e}")
    else:
        print(f"[ERROR] Upload fail ho gaya: {result.stderr}")

if __name__ == "__main__":
    today_date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    if len(sys.argv) > 1:
        task_type = sys.argv[1]
        
        if task_type == "nifty":
            print("\n--- Nifty Data Backup & Cleanup ---")
            nifty_zip = compress_folder_max(NIFTY_DATA_DIR, f"nifty_data_{today_date}.zip")
            upload_and_cleanup(nifty_zip, NIFTY_DATA_DIR)
            
        elif task_type == "mcx":
            print("\n--- MCX Data Backup & Cleanup ---")
            mcx_zip = compress_folder_max(MCX_DATA_DIR, f"mcx_data_{today_date}.zip")
            upload_and_cleanup(mcx_zip, MCX_DATA_DIR)
    else:
        print("\n--- Running Both for Testing ---")
        nifty_zip = compress_folder_max(NIFTY_DATA_DIR, f"nifty_data_{today_date}.zip")
        upload_and_cleanup(nifty_zip, NIFTY_DATA_DIR)
        
        mcx_zip = compress_folder_max(MCX_DATA_DIR, f"mcx_data_{today_date}.zip")
        upload_and_cleanup(mcx_zip, MCX_DATA_DIR)