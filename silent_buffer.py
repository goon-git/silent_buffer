import os
import shutil
from pydub import AudioSegment

def process_single_wav(file_path, output_folder, target_buffer_ms=500, fade_ms=10, silence_threshold_db=-60.0, generate_mp3=True, mp3_bitrate="320k"):
    """
    Processes a single WAV file: checks silence, appends buffer if needed, 
    and handles WAV copying/exporting and optional MP3 generation.
    """
    if not filename_is_wav(file_path):
        print(f"[!] ERROR: '{os.path.basename(file_path)}' is not a WAV file. Skipping.")
        return

    filename = os.path.basename(file_path)
    original_audio = AudioSegment.from_wav(file_path)
    
    # Analyze the first 500ms of the WAV file
    beginning_segment = original_audio[:target_buffer_ms]
    intro_volume = beginning_segment.dBFS
    
    # Prepare output paths
    base_name = os.path.splitext(filename)[0]
    wav_output_path = os.path.join(output_folder, filename)
    mp3_output_path = os.path.join(output_folder, f"{base_name}.mp3")
    
    # --- CASE 1: File already has enough silence ---
    if intro_volume <= silence_threshold_db:
        print(f"[-] VERIFIED: '{filename}' already has ≥ 0.5s of silence (Intro Vol: {intro_volume:.1f} dBFS).")
        
        # Always copy the original verified WAV file over
        shutil.copy2(file_path, wav_output_path)
        print(f"    -> Copied original WAV over:  {wav_output_path}")
        
        # Optional MP3 Generation
        if generate_mp3:
            original_audio.export(mp3_output_path, format="mp3", bitrate=mp3_bitrate)
            print(f"    -> Converted original to MP3: {mp3_output_path}")
            
    # --- CASE 2: File needs processing ---
    else:
        print(f"[+] PROCESSING: '{filename}' (Intro Vol: {intro_volume:.1f} dBFS is too loud. Adding buffer...)")
        
        # Generate matching digital silence
        file_silence = AudioSegment.silent(duration=target_buffer_ms, frame_rate=original_audio.frame_rate)
        file_silence.frame_width = original_audio.frame_width
        
        # Apply micro fade-in to smooth out zero-crossing clicks
        smoothed_audio = original_audio.fade_in(fade_ms)
        
        # Glue them together
        final_output = file_silence + smoothed_audio
        
        # Always export the newly buffered audio as a pristine WAV
        final_output.export(wav_output_path, format="wav")
        print(f"    -> Exported buffered WAV: {wav_output_path}")
        
        # Optional MP3 Generation
        if generate_mp3:
            final_output.export(mp3_output_path, format="mp3", bitrate=mp3_bitrate)
            print(f"    -> Exported buffered MP3: {mp3_output_path}")


def filename_is_wav(path):
    return path.lower().endswith('.wav')


def run_audio_pipeline(target_path, mode="folder", target_buffer_ms=500, fade_ms=10, silence_threshold_db=-60.0, generate_mp3=True, mp3_bitrate="320k"):
    """
    Main orchestration function supporting both "folder" and "file" execution modes.
    """
    if mode == "file":
        if not os.path.isfile(target_path):
            print(f"[!] ERROR: File not found at '{target_path}'")
            return
            
        # For a single file, put the output in a 'processed_uploads' folder next to the file
        parent_dir = os.path.dirname(target_path)
        output_folder = os.path.join(parent_dir, "processed_uploads")
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        process_single_wav(target_path, output_folder, target_buffer_ms, fade_ms, silence_threshold_db, generate_mp3, mp3_bitrate)

    elif mode == "folder":
        if not os.path.isdir(target_path):
            print(f"[!] ERROR: Folder not found at '{target_path}'")
            return
            
        output_folder = os.path.join(target_path, "processed_uploads")
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        for filename in os.listdir(target_path):
            if filename_is_wav(filename):
                file_path = os.path.join(target_path, filename)
                process_single_wav(file_path, output_folder, target_buffer_ms, fade_ms, silence_threshold_db, generate_mp3, mp3_bitrate)
    else:
        print("[!] ERROR: Invalid RUN_MODE selected. Choose 'folder' or 'file'.")


if __name__ == "__main__":
    # --- CONFIGURATION CONTROLS ---
    # Choose execution mode: "folder" or "file"
    RUN_MODE = "file"  
    
    # Provide the path to the folder OR the single file depending on RUN_MODE
    TARGET_PATH = "./my_songs/heavy_funk_groove_master.wav"   
    
    # Toggle this to True or False to enable/disable MP3 creation
    GENERATE_MP3 = True  
    
    # Audio Specs
    SILENCE_THRESHOLD = -60.0         # dBFS level to qualify as silence
    BITRATE = "320k"                  # Quality for MP3 generation
    # ------------------------------
    
    if os.path.exists(TARGET_PATH):
        mode_string = "WAV & MP3" if GENERATE_MP3 else "WAV-Only"
        print(f"Starting Smart Audio Export ({RUN_MODE.upper()} mode - {mode_string} Pipeline)...\n" + "="*60)
        
        run_audio_pipeline(
            TARGET_PATH,
            mode=RUN_MODE,
            silence_threshold_db=SILENCE_THRESHOLD, 
            generate_mp3=GENERATE_MP3, 
            mp3_bitrate=BITRATE
        )
        
        print("="*60 + "\nProcess complete. Check the 'processed_uploads' folder.")
    else:
        print(f"[!] ERROR: The path '{TARGET_PATH}' does not exist. Please check your configuration controls.")