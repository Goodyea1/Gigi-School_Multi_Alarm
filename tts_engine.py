# core/tts_engine.py
import pyttsx3
import threading
import time
import platform


class TTSEngine:
    def _init_(self):
        self._lock = threading.Lock()
        self.engine = self._init_engine()

    def _init_engine(self):
        try:
            engine = pyttsx3.init()
        except Exception:
            time.sleep(0.5)
            try:
                engine = pyttsx3.init()
            except Exception as e:
                print("[TTS] FAILED to initialize engine:", e)
                return None

        # Select a stable Windows voice (sapi5)
        try:
            voices = engine.getProperty("voices")
            if voices:
                chosen = None
                for v in voices:
                    vid = getattr(v, "id", "").lower()
                    if "sapi" in vid or "sapi5" in vid:
                        chosen = v.id
                        break

                if not chosen:
                    chosen = voices[0].id

                engine.setProperty("voice", chosen)
                print(f"[TTS] Using voice: {chosen}")
        except Exception as e:
            print("[TTS] voice selection failed:", e)

        return engine

    def speak(self, text, repeat=1):
        if not self.engine:
            print("[TTS] Engine unavailable.")
            return

        def _speak():
            with self._lock:
                try:
                    print(f"[TTS] Speaking '{text}' x{repeat}")
                    for _ in range(max(1, int(repeat))):
                        self.engine.say(text)
                        self.engine.runAndWait()
                except Exception as e:
                    print("[TTS ERROR]", e)

        thread = threading.Thread(target=_speak, daemon=True)
        thread.start()
