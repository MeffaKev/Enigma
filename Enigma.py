from PlugBoard import PlugBoard
from Rotor import Rotor
from Reflector import Reflector

class Enigma:
    def __init__(self, rotors: list[Rotor], reflector: Reflector, plugboard: PlugBoard = None):
        """Initializes the Enigma machine.

        Args:
            rotors (list[Rotor]): List of exactly 3 rotors, ordered [Left, Middle, Right].
            reflector (Reflector): The reflector unit.
            plugboard (PlugBoard, optional): The plugboard. If None, an empty plugboard is created.
        """
        if len(rotors) != 3:
            raise ValueError("Enigma machine must have exactly 3 rotors")
        
        self.rotors = rotors
        self.reflector = reflector
        self.plugboard = plugboard if plugboard is not None else PlugBoard()

    def step(self) -> None:
        """Determines which rotors will advance based on notches and double-stepping logic, then steps them.

        Stepping rules:
        - The rightmost (fast) rotor always steps on every keypress.
        - The middle rotor steps if the right rotor is at its notch position,
          OR if the middle rotor itself is at its notch position (triggering the double-step).
        - The leftmost (slow) rotor steps if the middle rotor is at its notch position.
        """
        left_rotor = self.rotors[0]
        middle_rotor = self.rotors[1]
        right_rotor = self.rotors[2]

        # Check notches BEFORE any rotor steps
        right_at_notch = right_rotor.is_at_notch()
        middle_at_notch = middle_rotor.is_at_notch()

        # Determine stepping action
        step_right = True
        step_middle = right_at_notch or middle_at_notch
        step_left = middle_at_notch

        # Rotate them simultaneously
        if step_left:
            left_rotor.step()
        if step_middle:
            middle_rotor.step()
        if step_right:
            right_rotor.step()

    def encrypt_char(self, char: str) -> str:
        """Encrypts a single alphabetical character, advancing the rotors first.

        Non-alphabetic characters are returned as-is without advancing the rotors.

        Args:
            char (str): Input character.

        Returns:
            str: Encrypted character.
        """
        char = char.upper()
        if not char.isalpha() or len(char) != 1:
            return char

        # 1. Step the rotors first
        self.step()

        # 2. First pass through the plugboard
        char = self.plugboard.into_plugboard(char)

        # Convert to 0-25 index
        val = ord(char) - ord('A')

        # 3. Forward pass through rotors (Right -> Middle -> Left)
        val = self.rotors[2].forward(val)
        val = self.rotors[1].forward(val)
        val = self.rotors[0].forward(val)

        # 4. Reflector pass
        val = self.reflector.reflect(val)

        # 5. Backward pass through rotors (Left -> Middle -> Right)
        val = self.rotors[0].backward(val)
        val = self.rotors[1].backward(val)
        val = self.rotors[2].backward(val)

        # Convert index back to character
        char = chr(val + ord('A'))

        # 6. Second pass through the plugboard
        char = self.plugboard.into_plugboard(char)

        return char

    def encrypt_message(self, message: str) -> str:
        """Encrypts or decrypts a full message string.

        Formatting (spaces, punctuation, newlines) is preserved as-is.

        Args:
            message (str): Input message.

        Returns:
            str: Encrypted message.
        """
        encrypted_chars = []
        for char in message:
            encrypted_chars.append(self.encrypt_char(char))
        return "".join(encrypted_chars)
