ENTRY = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

# Standard WWII Reflector wirings
UKW_B = 'YRUHQSLDPXNGOKMIEBFZCWVJAT'
UKW_C = 'FVPJIAOYEDRZXWGCTKUQSBNMHL'

class Reflector:
    def __init__(self, wiring: str):
        """Initializes the reflector with the given wiring.

        Args:
            wiring (str): The 26-letter reflector wiring string.
        """
        self.wiring = wiring

    def reflect(self, char_idx: int) -> int:
        """Symmetrically maps an input character index to an output character index.

        Args:
            char_idx (int): Input character index (0-25).

        Returns:
            int: Reflected output character index (0-25).
        """
        out_char = self.wiring[char_idx]
        return ENTRY.find(out_char)
