# core/audio_player.py
import pygame
import threading
import os
from .file_utils import resource_path


class AudioPlayer:
    def __init__(self):   # FIXED: correct __init__
        try:
            pygame.mixer.init()
        except Exception:
            pygame.mixer.quit()
            pygame.mixer.init()

        self._lock = threading.Lock()

    def play(self, filepath, duration_seconds=None):
        def _play():
            with self._lock:
                try:
                    # Resolve path inside PyInstaller bundle
                    if not os.path.isabs(filepath):
                        filepath_resolved = resource_path(f"data {filepath}")
                    else:
                        filepath_resolved = filepath

                    print(f"[AUDIO] Resolved path: {filepath_resolved}")

                    if not os.path.exists(filepath_resolved):
                        print(f"[AUDIO] File NOT FOUND: {filepath_resolved}")
                        return

                    # Ensure mixer is initialized
                    try:
                        if pygame.mixer.get_init() is None:
                            pygame.mixer.quit()
                            pygame.mixer.init()
                    except Exception as e:
                        print("[AUDIO] Mixer re-init failed:", e)

                    pygame.mixer.music.load(filepath_resolved)

                    # loops = 0 means play once, -1 = loop forever
                    loops = 0 if duration_seconds else -1
                    pygame.mixer.music.play(loops=loops)

                    # If a duration is defined, stop after time
                    if duration_seconds:
                        pygame.time.delay(int(duration_seconds * 1000))
                        pygame.mixer.music.stop()

                except Exception as e:
                    print("[AUDIO ERROR]", e)

        t = threading.Thread(target=_play, daemon=True)
        t.start()

    def stop(self):
        with self._lock:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass
