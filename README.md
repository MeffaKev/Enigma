# WWII Enigma M3 Encryption Machine Simulator

A highly accurate, fully featured, and interactive command-line simulation of the World War II German military **Enigma I / M3** cipher machine, written in pure Python with no external library dependencies.

This simulator models the mechanical and electrical operations of the original Enigma, including rotor wiring, ring settings, Turnover notches, the double-stepping anomaly, the plugboard, and the reflector.

---

## ⚡ Key Features

* **Authentic Rotors (I - V):** Replicates the exact wiring tables and physical turnover notches of standard army and navy rotors.
* **Ringstellung (Ring Settings):** Complete support for shifting the internal wiring relative to the outer casing.
* **Double-Stepping Mechanics:** Emulates the physical pawl-and-ratchet mechanical turnover logic, including the famous double-stepping of the middle rotor.
* **Symmetric Reflectors (UKW-B & UKW-C):** Includes standard WWII reflectors.
* **Validated Plugboard:** Supports up to 10 cables, ensuring no double-plugging or self-plugging occurs, raising custom validation exceptions if rules are violated.
* **Interactive Terminal UI (TUI):** A rich command-line mode that features:
  * **Real-time Keyboard Listeners:** Characters encrypt instantly as you type (no need to press `Enter`).
  * **Visual Lampboard:** Simulates the light bulb panel, highlighting the encrypted output letter in real-time.
  * **Rotor Position Windows:** Shows window positions changing as they rotate.
  * **Full Undo Support (`Backspace`):** Reverts character input/output buffers and restores the exact rotor positions from history.
  * **Live Signal Path Trace:** Breaks down exactly how the electrical signal traveled through the machine (Plugboard ➔ Rotors R-to-L ➔ Reflector ➔ Rotors L-to-R ➔ Plugboard).

---

## 📂 Codebase Structure

* `main.py` — Main entrypoint: contains the TUI drawing loop, real-time keyboard listener, and CLI parser.
* `Enigma.py` — Orchestrates the encryption flow and determines rotor stepping logic on each key press.
* `Rotor.py` — Defines the rotor configurations (I-V), combined offset mathematics for ring settings, and turnover triggers.
* `Reflector.py` — Handles the UKW-B and UKW-C reflector wiring and reflection logic.
* `PlugBoard.py` — Implements letter swapping and connection rules.
* `Enigma_Errors.py` — Contains custom validation errors for plugboard constraint checking.

---

## 🚀 Getting Started

### Prerequisites

* Python 3.6 or higher.
* Compatible with Linux and macOS terminals (uses the `termios` and `tty` modules for raw real-time keyboard capture in interactive mode).

### Installation

No installation required! Simply clone the repository:

```bash
git clone https://github.com/MeffaKev/Enigma.git
cd Enigma
```

---

## 🕹️ Usage

The script can be run in two modes: **Interactive TUI Mode** (default) or **Single-Line CLI Mode**.

### 1. Interactive TUI Mode
To start the interactive simulator with default settings (Rotors: I,II,III; Rings: A,A,A; Start: A,A,A):

```bash
python main.py
```

* **Type A-Z:** Encrypts characters on keypress, advances the rotors, lights up the corresponding lamp, and appends to the buffers.
* **Space:** Inserts a space (does not step rotors).
* **Backspace:** Undos the last step, reverting the rotor windows and deleting the last character.
* **Esc / Ctrl+C / Ctrl+D:** Safely exits the simulation and prints the final input/output streams.

#### Configuring the TUI
You can start the TUI with any custom daily key sheet configuration using CLI arguments:

```bash
python main.py -r II,V,III -g D,K,X -p Y,W,Y -s "AD ET FU GQ HM JL NV PZ"
```

### 2. Single-Line CLI Mode
If you provide the `-t` or `--text` argument, the script will encrypt the text non-interactively, print the output, and exit. This is ideal for scripting or quick tests.

```bash
python main.py -r I,II,III -p A,B,C -t "HELLO WORLD"
```

---

## ⚙️ Configuration Arguments

* `-r`, `--rotors` (default: `"I,II,III"`): Comma-separated list of 3 rotors from Left to Right (choose from `I`, `II`, `III`, `IV`, `V`).
* `-g`, `--rings` (default: `"A,A,A"`): Comma-separated Ring Settings (letters `A-Z` or numbers `1-26`), e.g., `A,A,A` or `1,1,1`.
* `-p`, `--positions` (default: `"A,A,A"`): Comma-separated Initial Rotor Positions (`A-Z`), e.g., `A,A,A`.
* `-f`, `--reflector` (default: `"B"`): Reflector type (choose `B` or `C`).
* `-s`, `--plugs` (default: `""`): Plugboard cable connections, separated by spaces, e.g., `"AB CD EF"`.
* `-t`, `--text` (default: `""`): Message text to encrypt immediately without starting the TUI.

---

## 🎯 Verification Example

Enigma is a symmetric cipher; using the same configuration to encrypt ciphertext will yield the original plaintext.

### Encryption
```bash
python main.py -r II,V,III -g D,K,X -p Y,W,Y -s "AD ET FU GQ HM JL NV PZ" -t "HELLO THE BOMB DEFUSAL CODE IS FOUR TWO ZERO SIX NINE SIX NINE FOUR TWO ZERO"
```
**Output:**
```
ZNAPQ DCS PKKT PDCQUYJ AGPW CM HQRO GHV TOQV BDS ERSS MYI ZSFP UHBE DTI OSTL
```

### Decryption
```bash
python main.py -r II,V,III -g D,K,X -p Y,W,Y -s "AD ET FU GQ HM JL NV PZ" -t "ZNAPQ DCS PKKT PDCQUYJ AGPW CM HQRO GHV TOQV BDS ERSS MYI ZSFP UHBE DTI OSTL"
```
**Output:**
```
HELLO THE BOMB DEFUSAL CODE IS FOUR TWO ZERO SIX NINE SIX NINE FOUR TWO ZERO
```
