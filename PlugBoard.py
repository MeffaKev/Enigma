from Enigma_Errors import ExceededMaximumPLugsError, InvalidPlugError, PlugAlreadyUsedError

MAX_PLUGS = 10

class PlugBoard:
    def __init__(self):
        self.plug_count = 0
        self.plug_board = {}

    def Add_Plug(self, plug_left_end: str, plug_right_end: str) -> None:
        """Adds a plug to the plugboard. Plugs perform simple letter substitution by swapping letters that are "plugged" together.

        Args:
            plug_left_end (str): Letter to connect the left side of the plug to.
            plug_right_end (str): Letter to connect the right side of the plug to.

        Raises:
            ExceededMaximumPLugsError: If the plugboard already has 10 plugs.
            PlugAlreadyUsedError: If either letter is already connected.
            ValueError: If trying to plug a letter to itself or inputs are not single characters.
        """
        plug_left_end = plug_left_end.upper()
        plug_right_end = plug_right_end.upper()

        if len(plug_left_end) != 1 or len(plug_right_end) != 1:
            raise ValueError("Plug ends must be single letters")

        if plug_left_end == plug_right_end:
            raise ValueError("Cannot plug a letter to itself")

        # Raise error if more than 10 plugs are added
        if self.plug_count >= MAX_PLUGS:
            raise ExceededMaximumPLugsError(self.plug_count + 1)

        # Check for plug already in use and raise error
        if plug_left_end in self.plug_board:
            raise PlugAlreadyUsedError(plug_left_end)
        if plug_right_end in self.plug_board:
            raise PlugAlreadyUsedError(plug_right_end)

        # Connect both ways
        self.plug_board[plug_left_end] = plug_right_end
        self.plug_board[plug_right_end] = plug_left_end
        self.plug_count += 1

    def Remove_Plug(self, plug_left_end: str, plug_right_end: str) -> None:
        """Removes a plug from the plugboard.

        Args:
            plug_left_end (str): One letter of the plug connection.
            plug_right_end (str): The other letter of the plug connection.
        """
        plug_left_end = plug_left_end.upper()
        plug_right_end = plug_right_end.upper()

        if (self.plug_board.get(plug_left_end) == plug_right_end and 
            self.plug_board.get(plug_right_end) == plug_left_end):
            del self.plug_board[plug_left_end]
            del self.plug_board[plug_right_end]
            self.plug_count -= 1
        else:
            raise InvalidPlugError()

    def into_plugboard(self, char: str) -> str:
        """Passes a string through the plugboard translation table."""
        # Create a translation table from the dictionary
        plug_table = str.maketrans(self.plug_board)

        # The translate function will swap letters in the dictionary
        return char.translate(plug_table)
