import os
from pydub import AudioSegment

INPUT_DIR = "mp3"
OUTPUT_DIR = "mp3_processed"
TARGET_DBFS = -16.0

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def match_target_amplitude(sound, target_dBFS):
    change_in_dBFS = target_dBFS - sound.dBFS
    return sound.apply_gain(change_in_dBFS)

def process_file(filename):
    input_path = os.path.join(INPUT_DIR, filename)
    output_path = os.path.join(OUTPUT_DIR, filename)

    try:
        # Load audio
        audio = AudioSegment.from_mp3(input_path)
        
        # Normalize volume to target dBFS
        normalized_audio = match_target_amplitude(audio, TARGET_DBFS)
        
        # Export
        normalized_audio.export(output_path, format="mp3")
        return True, None

    except Exception as e:
        return False, str(e)


from joblib import Parallel, delayed
from tqdm import tqdm

def process_file_wrapper(filename):
    success, error = process_file(filename)
    return success, error, filename

def main():
    ensure_dir(OUTPUT_DIR)
    
    files = [f for f in os.listdir(INPUT_DIR) if f.lower().endswith('.mp3')]
    total = len(files)
    print(f"Found {total} MP3 files. Processing with parallel jobs...")
    
    # Run in parallel using all available cores
    results = Parallel(n_jobs=-1)(
        delayed(process_file_wrapper)(f) for f in tqdm(files)
    )
    
    success_count = sum(1 for s, e, f in results if s)
    errors = [(f, e) for s, e, f in results if not s]
    
    print(f"\nDone! Processed {success_count}/{total} files.")
    if errors:
        print(f"Errors ({len(errors)}):")
        for f, e in errors[:10]:
            print(f"  {f}: {e}")
    print(f"Saved to {OUTPUT_DIR}/")

if __name__ == "__main__":
    main()
