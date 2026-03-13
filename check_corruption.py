import os

root = r'f:\arun\pro_money\SentinelAI-Real-Time-Threat-Detection-System--main'
corrupt = []
long_paths = []

print("Scanning all files...")

count = 0
for dp, dn, fn in os.walk(root):
    # Don't try to byte-read massive dependency folders, just check their path lengths
    # because they contain 100,000+ files and freeze the OS file-reader
    skip_read = ('node_modules' in dp or '.venv' in dp or '.git' in dp)
    
    for f in fn:
        fp = os.path.join(dp, f)
        count += 1
        
        # Check if the path is too long for Windows zip extractor (usually 260 chars MAX_PATH)
        if len(fp) > 230:
            long_paths.append(fp)
            
        if skip_read:
            continue
            
        # Try opening and reading a chunk to see if the project files are corrupt/unreadable
        try:
            with open(fp, 'rb') as file:
                file.read(4096)
        except Exception as e:
            corrupt.append((fp, e))
        
        if count % 5000 == 0:
            print(f"Scanned {count} files...")
            
        # Check if the path is too long for Windows zip extractor (usually 260 chars MAX_PATH)
        if len(fp) > 240:
            long_paths.append(fp)
            
        # Try opening and reading a chunk to see if the OS considers it corrupt/unreadable
        try:
            with open(fp, 'rb') as file:
                file.read(4096)
        except Exception as e:
            corrupt.append((fp, e))

print(f"\n--- RESULTS ---")
print(f"Scan complete. Found {len(corrupt)} unreadable/corrupt files.")
for f, e in corrupt:
    print(f"UNREADABLE: {f} - Error: {e}")

print(f"\nFound {len(long_paths)} files with extremely long paths.")
print("Long paths are the #1 reason Windows fails to extract zipped projects.")

if len(long_paths) > 20:
    print(f"Showing first 20 of {len(long_paths)} long paths...")
    
for f in long_paths[:20]:
    print(f"LONG PATH ({len(f)} chars): {f}")
