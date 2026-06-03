import threading
import time

class SoundManager:
    def __init__(self):
        self.enabled = False
        self._init_done = False
        self.midi_out = None
        self._lock = threading.Lock()
        
    def _initialize(self):
        if self._init_done: return
        try:
            import pygame
            import pygame.midi
            
            # Note: We do not call pygame.init() as it might open a window.
            # We only init midi.
            pygame.midi.init()
            
            port = pygame.midi.get_default_output_id()
            if port != -1:
                self.midi_out = pygame.midi.Output(port, 0)
                # Marimba (12) or Acoustic Grand (0) or Kalimba (108)
                self.midi_out.set_instrument(11) # Vibraphone
                self._init_done = True
            else:
                print("No default MIDI output found.")
        except Exception as e:
            print(f"Failed to init pygame midi: {e}")
            self._init_done = False

    def toggle(self):
        self.enabled = not self.enabled
        if self.enabled and not self._init_done:
            self._initialize()
        return self.enabled

    def play(self, value, max_value, pan=0.0):
        """
        Play a sound corresponding to 'value' relative to 'max_value'.
        """
        if not self.enabled or not self._init_done or not self.midi_out:
            return
            
        if max_value <= 0: max_value = 1
        
        # Map to C Major Pentatonic scale for pleasing sound (C, D, E, G, A)
        pentatonic = [0, 2, 4, 7, 9]
        octaves = 5
        total_notes = len(pentatonic) * octaves
        
        idx = int((value / max_value) * (total_notes - 1))
        
        octave = idx // len(pentatonic)
        note_in_scale = pentatonic[idx % len(pentatonic)]
        
        # 36 is C2
        midi_note = 48 + (octave * 12) + note_in_scale
        midi_note = min(127, max(0, midi_note))
        
        # Pan doesn't easily translate to standard simple MIDI without CC messages,
        # so we'll just focus on polyphonic notes.
        
        threading.Thread(target=self._play_note_async, args=(midi_note, 100, 0.1), daemon=True).start()

    def _play_note_async(self, note, velocity, duration):
        with self._lock:
            try:
                self.midi_out.note_on(note, velocity)
            except:
                pass
        
        time.sleep(duration)
        
        with self._lock:
            try:
                self.midi_out.note_off(note, velocity)
            except:
                pass
