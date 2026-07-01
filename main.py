import sys
import argparse
import os

# Import our Enigma classes
from Enigma import Enigma
from Rotor import Rotor, ROTOR_I, ROTOR_II, ROTOR_III, ROTOR_IV, ROTOR_V
from Reflector import Reflector, UKW_B, UKW_C
from PlugBoard import PlugBoard

ENTRY = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

ROTOR_MAP = {
    "I": ROTOR_I,
    "II": ROTOR_II,
    "III": ROTOR_III,
    "IV": ROTOR_IV,
    "V": ROTOR_V
}

REFLECTOR_MAP = {
    "B": UKW_B,
    "C": UKW_C
}

# ANSI Colors
GOLD = "33;1"      # Yellow/Gold bold
GRAY = "90"        # Gray
CYAN = "36;1"      # Cyan bold
GREEN = "32;1"     # Green bold
RED = "31;1"       # Red bold

def color_text(text, color_code):
    return f"\033[{color_code}m{text}\033[0m"

def getch():
    """Reads a single key press from the user in the terminal without requiring Enter."""
    import tty
    import termios
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(sys.stdin.fileno())
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch

def trace_encryption_path(machine, char: str) -> dict:
    """Computes and returns the step-by-step electrical path of a character through the current machine state."""
    char = char.upper()
    path = {}
    path['input'] = char
    
    # 1. Plugboard In
    pb_out = machine.plugboard.into_plugboard(char)
    path['plug_forward'] = f"{char} ➔ {pb_out}"
    
    val = ord(pb_out) - ord('A')
    
    # 2. Rotors Right-to-Left
    r_val = machine.rotors[2].forward(val)
    path['r_rotor_forward'] = f"{ENTRY[val]}➔{ENTRY[r_val]}"
    
    m_val = machine.rotors[1].forward(r_val)
    path['m_rotor_forward'] = f"{ENTRY[r_val]}➔{ENTRY[m_val]}"
    
    l_val = machine.rotors[0].forward(m_val)
    path['l_rotor_forward'] = f"{ENTRY[m_val]}➔{ENTRY[l_val]}"
    
    # 3. Reflector
    ref_val = machine.reflector.reflect(l_val)
    path['reflector'] = f"{ENTRY[l_val]} ➔ {ENTRY[ref_val]}"
    
    # 4. Rotors Left-to-Right
    l_val_back = machine.rotors[0].backward(ref_val)
    path['l_rotor_backward'] = f"{ENTRY[ref_val]}➔{ENTRY[l_val_back]}"
    
    m_val_back = machine.rotors[1].backward(l_val_back)
    path['m_rotor_backward'] = f"{ENTRY[l_val_back]}➔{ENTRY[m_val_back]}"
    
    r_val_back = machine.rotors[2].backward(m_val_back)
    path['r_rotor_backward'] = f"{ENTRY[m_val_back]}➔{ENTRY[r_val_back]}"
    
    # 5. Plugboard Out
    final_char = machine.plugboard.into_plugboard(ENTRY[r_val_back])
    path['plug_backward'] = f"{ENTRY[r_val_back]} ➔ {final_char}"
    path['output'] = final_char
    
    return path

def draw_enigma_state(machine, plaintext, ciphertext, last_in="", last_out="", last_path=None):
    """Draws the beautiful Enigma TUI layout in the console."""
    # Clear screen using ANSI escape codes
    sys.stdout.write("\033[H\033[2J")
    sys.stdout.flush()

    print(color_text("┌────────────────────────────────────────────────────────────────────────┐", GOLD))
    print(color_text("│                   ⚡ WWII ENIGMA M3 SIMULATOR ⚡                        │", GOLD))
    print(color_text("└────────────────────────────────────────────────────────────────────────┘", GOLD))
    print()

    # Rotors section
    left_rot = machine.rotors[0]
    mid_rot = machine.rotors[1]
    right_rot = machine.rotors[2]

    print("  " + color_text("[ ROTORS & SETTINGS ]", CYAN))
    print("    Order:        Left (Slow)       Middle (Med)       Right (Fast)")
    print(f"    Rotor Name:   [ Rotor {left_rot.name:<3} ]     [ Rotor {mid_rot.name:<3} ]     [ Rotor {right_rot.name:<3} ]")
    
    # Format window letters with black text on white background
    win_l = f"\033[47;30;1m  {left_rot.get_window_letter()}  \033[0m"
    win_m = f"\033[47;30;1m  {mid_rot.get_window_letter()}  \033[0m"
    win_r = f"\033[47;30;1m  {right_rot.get_window_letter()}  \033[0m"
    
    print(f"    Window:          {win_l}            {win_m}            {win_r}")
    
    # Ring settings
    ring_l = f"{left_rot.ring_setting + 1:02d}"
    ring_m = f"{mid_rot.ring_setting + 1:02d}"
    ring_r = f"{right_rot.ring_setting + 1:02d}"
    print(f"    Rings:          [ {ring_l} ]            [ {ring_m} ]            [ {ring_r} ]")
    print()

    # Configuration section
    print("  " + color_text("[ CONFIGURATION ]", CYAN))
    reflector_name = "UKW-B" if machine.reflector.wiring == UKW_B else "UKW-C"
    print(f"    Reflector:    {reflector_name}")
    
    # Format plugboard connections
    pb_pairs = []
    seen = set()
    for k, v in machine.plugboard.plug_board.items():
        if k not in seen:
            pb_pairs.append(f"{k}-{v}")
            seen.add(k)
            seen.add(v)
    pb_str = " ".join(pb_pairs) if pb_pairs else "None"
    print(f"    Plugboard:    {color_text(pb_str, '35;1')}")
    print()

    # Lampboard
    print("  " + color_text("[ LAMPBOARD ]", CYAN))
    
    row1 = "Q W E R T Z U I O"
    row2 = "A S D F G H J K"
    row3 = "P Y X C V B N M L"

    def format_row(row_str, target_char):
        formatted = []
        for char in row_str.split():
            if char == target_char:
                formatted.append(f"\033[43;30;1m {char} \033[0m")
            else:
                formatted.append(f" {char} ")
        return "".join(formatted)

    print("     " + format_row(row1, last_out))
    print("       " + format_row(row2, last_out))
    print("     " + format_row(row3, last_out))
    print()

    # Message Streams
    print("  " + color_text("[ MESSAGE ]", CYAN))
    display_plain = plaintext[-60:]
    display_cipher = ciphertext[-60:]
    print(f"    Input:    {display_plain}")
    print(f"    Output:   {color_text(display_cipher, GREEN)}")
    print()

    # Signal Path Trace (if available)
    if last_path:
        print("  " + color_text("[ SIGNAL PATH TRACE ]", CYAN))
        p = last_path
        print(f"    Key Pressed:      {color_text(p['input'], GOLD)}")
        print(f"    Plugboard (In):   {p['plug_forward']}")
        print(f"    Rotors (R ➔ L):  {p['r_rotor_forward']} ➔ {p['m_rotor_forward']} ➔ {p['l_rotor_forward']}")
        print(f"    Reflector:        {p['reflector']}")
        print(f"    Rotors (L ➔ R):  {p['l_rotor_backward']} ➔ {p['m_rotor_backward']} ➔ {p['r_rotor_backward']}")
        print(f"    Plugboard (Out):  {p['plug_backward']}")
        print(f"    Lamp Lit:         {color_text(p['output'], GOLD)}")
        print()
    else:
        # Keep layout height completely stable when no key is pressed
        for _ in range(9):
            print()

    print(color_text("  Instructions: Type A-Z to encrypt. [Space] for space. [Backspace] to undo. [Esc] to quit.", GRAY))

def run_interactive_mode(machine):
    """Enters the main interactive console loop."""
    plaintext = ""
    ciphertext = ""
    history = []  # Stack to support undoing steps
    
    last_in = ""
    last_out = ""
    last_path = None
    
    # Hide cursor
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()
    
    try:
        draw_enigma_state(machine, plaintext, ciphertext)
        while True:
            try:
                ch = getch()
            except (KeyboardInterrupt, SystemExit):
                break
                
            # Exit on Ctrl+C (x03), Ctrl+D (x04), or Esc (x1b)
            if ch in ('\x03', '\x04', '\x1b'):
                break
                
            # Handle Backspace
            if ch in ('\x7f', '\x08'):
                if plaintext:
                    # Pop from string buffers
                    plaintext = plaintext[:-1]
                    ciphertext = ciphertext[:-1]
                    
                    # Pop previous rotor positions and restore
                    prev_positions, prev_in, prev_out, prev_path = history.pop()
                    for i in range(3):
                        machine.rotors[i].position = prev_positions[i]
                        
                    if history:
                        _, last_in, last_out, last_path = history[-1]
                    else:
                        last_in = ""
                        last_out = ""
                        last_path = None
                else:
                    last_in = ""
                    last_out = ""
                    last_path = None
                    
                draw_enigma_state(machine, plaintext, ciphertext, last_in, last_out, last_path)
                continue
                
            # Handle Space
            if ch == ' ':
                plaintext += ' '
                ciphertext += ' '
                curr_pos = [r.position for r in machine.rotors]
                history.append((curr_pos, ' ', ' ', None))
                last_in = ' '
                last_out = ' '
                last_path = None
                draw_enigma_state(machine, plaintext, ciphertext, last_in, last_out, last_path)
                continue
                
            # Process alphabetical character
            if ch.isalpha():
                char = ch.upper()
                
                # Save rotor positions before stepping so we can revert to them on backspace
                curr_pos = [r.position for r in machine.rotors]
                
                # Encrypt (this advances the rotors first, then passes the current)
                cipher_char = machine.encrypt_char(char)
                
                # Reconstruct path based on the current (newly stepped) rotor state
                path = trace_encryption_path(machine, char)
                
                # Append to history
                history.append((curr_pos, char, cipher_char, path))
                
                plaintext += char
                ciphertext += cipher_char
                last_in = char
                last_out = cipher_char
                last_path = path
                
                draw_enigma_state(machine, plaintext, ciphertext, last_in, last_out, last_path)
    finally:
        # Show cursor again and clear screen on exit
        sys.stdout.write("\033[?25h\033[H\033[2J")
        sys.stdout.flush()
        print("Enigma session ended.")
        print(f"Final Plaintext:  {plaintext}")
        print(f"Final Ciphertext: {ciphertext}")

def main():
    parser = argparse.ArgumentParser(description="WWII Enigma Machine Simulator (M3)")
    parser.add_argument("-r", "--rotors", default="I,II,III", help="Comma-separated list of 3 rotors (I to V) from Left to Right, e.g., 'I,II,III'")
    parser.add_argument("-g", "--rings", default="A,A,A", help="Comma-separated Ring Settings (letters A-Z or numbers 1-26), e.g., 'A,A,A' or '1,1,1'")
    parser.add_argument("-p", "--positions", default="A,A,A", help="Comma-separated Initial Rotor Positions (letters A-Z), e.g., 'A,A,A'")
    parser.add_argument("-f", "--reflector", choices=["B", "C"], default="B", help="Reflector type (B or C) (default: B)")
    parser.add_argument("-s", "--plugs", default="", help="Plugboard pairings, e.g., 'AB CD EF' (default: none)")
    parser.add_argument("-t", "--text", default="", help="Input text to encrypt immediately (runs in CLI mode without starting the TUI)")

    args = parser.parse_args()

    # Parse Rotors
    rotor_names = [r.strip().upper() for r in args.rotors.split(",")]
    if len(rotor_names) != 3:
        print(color_text("Error: You must specify exactly 3 rotors (e.g., -r I,II,III)", RED))
        sys.exit(1)
    for name in rotor_names:
        if name not in ROTOR_MAP:
            print(color_text(f"Error: Invalid rotor name '{name}'. Must be one of: I, II, III, IV, V", RED))
            sys.exit(1)

    # Parse Ring Settings
    ring_inputs = [g.strip().upper() for g in args.rings.split(",")]
    if len(ring_inputs) != 3:
        print(color_text("Error: You must specify exactly 3 ring settings (e.g., -g A,A,A)", RED))
        sys.exit(1)
    ring_settings = []
    for r in ring_inputs:
        if r.isdigit():
            val = int(r)
            if 1 <= val <= 26:
                ring_settings.append(ENTRY[val - 1])
            else:
                print(color_text(f"Error: Invalid ring setting number '{r}'. Must be between 1 and 26.", RED))
                sys.exit(1)
        elif len(r) == 1 and r.isalpha():
            ring_settings.append(r)
        else:
            print(color_text(f"Error: Invalid ring setting '{r}'. Must be a letter A-Z or a number 1-26.", RED))
            sys.exit(1)

    # Parse Initial Positions
    pos_inputs = [p.strip().upper() for p in args.positions.split(",")]
    if len(pos_inputs) != 3:
        print(color_text("Error: You must specify exactly 3 initial rotor positions (e.g., -p A,A,A)", RED))
        sys.exit(1)
    for p in pos_inputs:
        if len(p) != 1 or not p.isalpha():
            print(color_text(f"Error: Invalid starting position '{p}'. Must be a single letter A-Z.", RED))
            sys.exit(1)

    # Create Reflector
    reflector_wiring = REFLECTOR_MAP[args.reflector.upper()]
    reflector = Reflector(reflector_wiring)

    # Create Plugboard
    plugboard = PlugBoard()
    if args.plugs:
        plug_pairs = args.plugs.upper().split()
        for pair in plug_pairs:
            if len(pair) != 2 or not pair.isalpha():
                print(color_text(f"Error: Invalid plugboard pair '{pair}'. Must be exactly 2 letters.", RED))
                sys.exit(1)
            try:
                plugboard.Add_Plug(pair[0], pair[1])
            except Exception as e:
                print(color_text(f"Error adding plugboard pair '{pair}': {e}", RED))
                sys.exit(1)

    # Instantiate Rotors
    rotors = []
    for i in range(3):
        r = Rotor(ROTOR_MAP[rotor_names[i]], ring_settings[i], pos_inputs[i])
        r.name = rotor_names[i]
        rotors.append(r)

    # Create Enigma machine instance
    machine = Enigma(rotors, reflector, plugboard)

    # CLI Mode vs TUI Mode
    if args.text:
        ciphertext = machine.encrypt_message(args.text)
        print(ciphertext)
    else:
        run_interactive_mode(machine)

if __name__ == "__main__":
    main()
