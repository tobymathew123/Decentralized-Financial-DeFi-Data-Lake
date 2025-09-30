from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware # ✅ CORRECTED IMPORT
import os
import json 
import time

# --- CONFIGURATION ---
RPC_URL = "https://polygon-mainnet.infura.io/v3/f437cac8ecde4df99f6b837337638945" 
START_BLOCK = 77075000  # Define a starting block for your data pull
END_BLOCK = 77076000    # Define an ending block (1001 blocks total)
OUTPUT_DIR = "raw_data"


# Create the output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 1. Establish the connection client
w3 = Web3(Web3.HTTPProvider(RPC_URL))

# 2. APPLY THE FIX: PoA Middleware
# Inject the correct middleware to bypass the extraData length check for Polygon/PoA chains
w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0) 


def test_connection():
    """Checks the connection and prints the current block height."""
    print("--- Running Connection Test ---")
    
    if w3.is_connected():
        print("✅ Connection established successfully!")
        latest_block = w3.eth.get_block_number()
        print(f"Current Blockchain Height (Latest Block): {latest_block}")
        return True
    else:
        print("❌ Connection failed. Check your RPC_URL.")
        return False


def fetch_and_load_blocks(start_block, end_block):
    """Fetches blocks in a range and saves the raw data (JSON) to the Data Lake (local folder)."""
    
    total_blocks = end_block - start_block + 1
    print(f"\n--- Starting Ingestion of {total_blocks} Blocks ({start_block} to {end_block}) ---")

    for block_num in range(start_block, end_block + 1):
        try:
            # 1. Extraction (E): Fetch the block and ALL transaction details
            block_data = w3.eth.get_block(block_num, full_transactions=True)
            
            # 2. Define the output path
            file_path = os.path.join(OUTPUT_DIR, f"block_{block_num}.json")
            
            # 3. Load (L): Save the RAW data to the local "Data Lake"
            with open(file_path, 'w') as f:
                json.dump(dict(block_data), f, indent=4, default=str)
                
            print(f"🚀 Extracted and loaded raw block {block_num} ({block_num - start_block + 1}/{total_blocks})")
            
            
            
        except Exception as e:
            # If a block fails for any other reason (e.g., API timeout), we log it and continue
            print(f"❌ Failed to process block {block_num}: {e}. Skipping block.")
            
    print(f"\n--- Batch Ingestion Complete: {total_blocks} blocks saved to {OUTPUT_DIR} ---")

# --- Main Execution ---
if __name__ == "__main__":
    if test_connection():
        fetch_and_load_blocks(START_BLOCK, END_BLOCK)