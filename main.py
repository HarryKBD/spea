import os
import sys
import argparse
import time
from datetime import datetime
import torch

# Agree to Coqui TTS terms of service automatically
os.environ["COQUI_TOS_AGREED"] = "1"

from TTS.api import TTS as XTTS
from melo.api import TTS as MeloTTS

class DualTTS:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.output_dir = "outputs"
        self.ref_dir = "reference_audio"
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.ref_dir, exist_ok=True)
        
        self.xtts_model = None
        self.melo_model_kr = None
        self.melo_model_en = None
        
        # Default settings
        self.config = {
            "xtts_ref": os.path.join(self.ref_dir, "soft_female.wav"),
            "global_speed": 1.0,
            "primary_engine": "all"
        }

    def load_xtts(self):
        if self.xtts_model is None:
            print("Loading XTTS v2 model... (This may take a while on first run)")
            # use_deepspeed is False by default to avoid extra dependency issues
            self.xtts_model = XTTS("tts_models/multilingual/multi-dataset/xtts_v2").to(self.device)
            print("XTTS v2 loaded.")

    def load_melo(self, lang="KR"):
        if lang == "KR" and self.melo_model_kr is None:
            print("Loading MeloTTS KR model...")
            self.melo_model_kr = MeloTTS(language='KR', device=self.device)
        elif lang == "EN" and self.melo_model_en is None:
            print("Loading MeloTTS EN model...")
            self.melo_model_en = MeloTTS(language='EN', device=self.device)

    def generate_xtts(self, text, output_path):
        self.load_xtts()
        # Language detection
        is_kr = any('\u3131' <= char <= '\u318e' or '\uac00' <= char <= '\ud7a3' for char in text)
        lang = "ko" if is_kr else "en"
        print(f"Generating with XTTS v2 (Lang: {lang})...")
        self.xtts_model.tts_to_file(
            text=text,
            speaker_wav=self.config["xtts_ref"],
            language=lang,
            file_path=output_path
        )

    def generate_melo(self, text, output_path):
        is_kr = any('\u3131' <= char <= '\u318e' or '\uac00' <= char <= '\ud7a3' for char in text)
        lang = "KR" if is_kr else "EN"
        self.load_melo(lang)
        
        model = self.melo_model_kr if lang == "KR" else self.melo_model_en
        # Fix HParams error: speaker_ids is already a dict in most versions, 
        # but let's check its type or just access it safely.
        speaker_ids = model.hps.data.spk2id
        
        print(f"Generating with MeloTTS (Lang: {lang})...")
        # In MeloTTS, KR model usually has speakers like 'KR', EN has 'EN-US', etc.
        # Let's try to find the key that matches or just use the first value.
        spk_id = None
        if hasattr(speaker_ids, 'get'):
            spk_id = speaker_ids.get(lang)
        
        if spk_id is None:
            # Fallback: get the first available speaker id
            spk_id = list(speaker_ids.values())[0] if isinstance(speaker_ids, dict) else 0
            
        model.tts_to_file(text, spk_id, output_path, speed=self.config["global_speed"])

    def generate_gpt_sovits(self, text, output_path):
        import requests
        import subprocess
        
        url = "http://127.0.0.1:9880/tts"
        
        # Check if API is running, if not, try to start it
        try:
            requests.get("http://127.0.0.1:9880/", timeout=2)
        except:
            print("GPT-SoVITS API not responding. Attempting to start server...")
            repo_path = os.path.join(os.getcwd(), "GPT_SoVITS_Repo")
            if os.path.exists(repo_path):
                # Use the virtual environment's python
                python_exe = sys.executable
                cmd = f"cd {repo_path} && nohup {python_exe} api_v2.py -a 127.0.0.1 -p 9880 > api.log 2>&1 &"
                subprocess.Popen(cmd, shell=True)
                print("Waiting for GPT-SoVITS API to initialize (this may take 20-30 seconds)...")
                
                # Wait for up to 60 seconds
                for _ in range(30):
                    time.sleep(2)
                    try:
                        requests.get("http://127.0.0.1:9880/", timeout=2)
                        print("GPT-SoVITS API is ready.")
                        break
                    except:
                        continue
            else:
                print("Error: GPT_SoVITS_Repo not found. Cannot start API server.")
                raise Exception("GPT-SoVITS API not found")

        is_kr = any('\u3131' <= char <= '\u318e' or '\uac00' <= char <= '\ud7a3' for char in text)
        text_lang = "ko" if is_kr else "en"
        print(f"Generating with GPT-SoVITS (Lang: {text_lang})...")
        
        url = "http://127.0.0.1:9880/tts"
        # We need the absolute path for the API server
        ref_path = os.path.abspath(self.config["xtts_ref"])
        
        params = {
            "text": text,
            "text_lang": text_lang,
            "ref_audio_path": ref_path,
            "prompt_lang": "en", # Default prompt language for the reference
            "prompt_text": "",
            "speed_factor": self.config["global_speed"],
            "media_type": "wav"
        }
        
        try:
            response = requests.get(url, params=params, timeout=120)
            if response.status_code == 200:
                with open(output_path, "wb") as f:
                    f.write(response.content)
            else:
                print(f"GPT-SoVITS Error: {response.status_code} - {response.text}")
                raise Exception(f"API returned status code {response.status_code}")
        except Exception as e:
            raise e

    def run_config(self):
        print("\n--- TTS Configuration ---")
        print(f"1. Tone/Emotion (Reference Audio): {self.config['xtts_ref']}")
        print(f"2. Global Speed: {self.config['global_speed']}x")
        print(f"3. Engines to use: {self.config['primary_engine']}")
        print("4. Exit")
        
        choice = input("\nSelect option to change (1-4): ")
        if choice == "1":
            files = [f for f in os.listdir(self.ref_dir) if f.endswith(('.wav', '.mp3'))]
            if not files:
                print("No audio files found in reference_audio folder.")
            else:
                print("\nAvailable reference files (Choose for specific Tone/Emotion):")
                for i, f in enumerate(files):
                    print(f"{i+1}. {f}")
                file_idx = int(input("Select file number: ")) - 1
                self.config["xtts_ref"] = os.path.join(self.ref_dir, files[file_idx])
        elif choice == "2":
            try:
                self.config["global_speed"] = float(input("Enter global speed (e.g., 1.0 for normal, 1.2 for fast): "))
            except ValueError:
                print("Invalid input. Please enter a number.")
        elif choice == "3":
            print("1. All (Comparison mode)")
            print("2. XTTS v2 only")
            print("3. MeloTTS only")
            print("4. GPT-SoVITS only")
            eng_choice = input("Select engine mode: ")
            mapping = {"1": "all", "2": "xtts", "3": "melo", "4": "gpt_sovits"}
            self.config["primary_engine"] = mapping.get(eng_choice, "all")
        
        print("Configuration updated.\n")

    def process(self, text):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if self.config["primary_engine"] in ["all", "both", "xtts"]:
            xtts_out = os.path.join(self.output_dir, f"{timestamp}_xtts.wav")
            try:
                self.generate_xtts(text, xtts_out)
                print(f"XTTS result saved to: {xtts_out}")
            except Exception as e:
                print(f"XTTS Error: {e}")

        if self.config["primary_engine"] in ["all", "both", "melo"]:
            melo_out = os.path.join(self.output_dir, f"{timestamp}_melo.wav")
            try:
                self.generate_melo(text, melo_out)
                print(f"MeloTTS result saved to: {melo_out}")
            except Exception as e:
                print(f"MeloTTS Error: {e}")

        if self.config["primary_engine"] in ["all", "gpt_sovits"]:
            gpt_out = os.path.join(self.output_dir, f"{timestamp}_gpt_sovits.wav")
            try:
                self.generate_gpt_sovits(text, gpt_out)
                print(f"GPT-SoVITS result saved to: {gpt_out}")
            except Exception as e:
                print(f"GPT-SoVITS Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="Tri-Engine TTS (XTTS v2, MeloTTS & GPT-SoVITS)")
    parser.add_argument("text", nargs="?", help="Text to convert to speech")
    parser.add_argument("-f", "--file", help="Text file to convert to speech")
    parser.add_argument("-config", action="store_true", help="Open configuration menu")
    
    args = parser.parse_args()
    
    tts_system = DualTTS()
    
    if args.config:
        tts_system.run_config()
        if not args.text and not args.file:
            return

    input_text = ""
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            input_text = f.read().strip()
    elif args.text:
        input_text = args.text
    
    if input_text:
        tts_system.process(input_text)
    else:
        if not args.config:
            parser.print_help()

if __name__ == "__main__":
    main()
