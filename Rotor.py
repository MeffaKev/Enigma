ENTRY = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

# Tuple contains (wiring, turnover notch)
ROTOR_I = ('EKMFLGDQVZNTOWYHXUSPAIBRCJ', 'Q')
ROTOR_II = ('AJDKSIRUXBLHWTMCQGZNPYFVOE', 'E')
ROTOR_III = ('BDFHJLCPRTXVZNYEIWGAKMUSQO', 'V')
ROTOR_IV = ('ESOVPZJAYQUIRHXLNFTGKDCMWB', 'J')
ROTOR_V = ('VZBRGITYUPSDNHLXAWMJQOFECK', 'Z')

class Rotor:
    def __init__(self, rotor_wiring_and_notch: tuple, ring_setting: str, initial_position: str):
        """Initializes the Enigma rotor.

        Args:
            rotor_wiring_and_notch (tuple): (wiring_string, notch_char)
            ring_setting (str): The Ringstellung letter (A-Z)
            initial_position (str): The initial position letter (A-Z)
        """
        self.wiring = rotor_wiring_and_notch[0]
        self.notch = rotor_wiring_and_notch[1]
        
        # Convert letters to 0-25 indices
        self.ring_setting = ENTRY.find(ring_setting.upper())
        self.position = ENTRY.find(initial_position.upper())
        
        # Build inverse wiring to make left-to-right (backward) lookup O(1)
        self.inverse_wiring = [""] * 26
        for i in range(26):
            forward_char = self.wiring[i]
            forward_idx = ENTRY.find(forward_char)
            self.inverse_wiring[forward_idx] = ENTRY[i]
        self.inverse_wiring = "".join(self.inverse_wiring)

    def forward(self, char_idx: int) -> int:
        """Right-to-left mapping. Takes index (0-25) and returns index (0-25)."""
        shift = (self.position - self.ring_setting) % 26
        entered_idx = (char_idx + shift) % 26
        out_char = self.wiring[entered_idx]
        out_idx = ENTRY.find(out_char)
        return (out_idx - shift) % 26

    def backward(self, char_idx: int) -> int:
        """Left-to-right mapping. Takes index (0-25) and returns index (0-25)."""
        shift = (self.position - self.ring_setting) % 26
        entered_idx = (char_idx + shift) % 26
        in_char = self.inverse_wiring[entered_idx]
        in_idx = ENTRY.find(in_char)
        return (in_idx - shift) % 26

    def step(self) -> None:
        """Advances the rotor by one position."""
        self.position = (self.position + 1) % 26

    def is_at_notch(self) -> bool:
        """Checks if the rotor's window letter is at the turnover notch."""
        return ENTRY[self.position] == self.notch

    def get_window_letter(self) -> str:
        """Returns the letter currently showing in the rotor's window."""
        return ENTRY[self.position]