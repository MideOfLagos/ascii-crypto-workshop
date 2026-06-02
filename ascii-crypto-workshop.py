#!/usr/bin/env python3
"""
ASCII CRYPTO WORKSHOP
A friendly desktop app for ASCII‑based encryption.
Because sometimes the command line is too lonely.

Author: A night owl who likes shifting bits and brewing coffee.
No AI wrote this – just Python, caffeine, and stubbornness.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys


class AsciiCryptographer:
    """
    Does the heavy lifting: shift cipher (Caesar on ASCII range 32‑126),
    XOR cipher, and a simple additive "ASCII math" cipher.
    Also gives you ASCII tables and code conversions.
    """

    # ------------------------------------------------------------------
    # 1. Shift Cipher – wraps around the printable ASCII band
    # ------------------------------------------------------------------
    def _shift_cipher(self, text: str, shift: int, encrypt: bool = True) -> str:
        """
        Shift each printable char (ASCII 32‑126) by `shift` positions.
        Non‑printable stuff (like newlines) is left alone – nobody likes
        a mangled newline.
        """
        direction = shift if encrypt else -shift
        result = []
        for ch in text:
            code = ord(ch)
            if 32 <= code <= 126:
                # Wrap around the 95‑character playground
                new_code = ((code - 32 + direction) % 95) + 32
                result.append(chr(new_code))
            else:
                result.append(ch)      # let those tabs and newlines live
        return ''.join(result)

    # -------------------------------------------------
    # 2. XOR Cipher – symmetric & magically reversible
    # -------------------------------------------------
    def _xor_cipher(self, text: str, key: str, encrypt: bool = True) -> str:
        """XOR each character with a repeated key (encryption == decryption)."""
        if not key:
            raise ValueError("XOR needs a key – can't XOR with nothing!")
        key_len = len(key)
        result = []
        for i, ch in enumerate(text):
            key_ord = ord(key[i % key_len])
            result.append(chr(ord(ch) ^ key_ord))
        return ''.join(result)

    # -------------------------------------------------------------
    # 3. ASCII Math Cipher – add/subtract key values (mod 50)
    # -------------------------------------------------------------
    def _ascii_math_cipher(self, text: str, key: str, encrypt: bool = True) -> str:
        """
        Add (encrypt) or subtract (decrypt) a number derived from the key.
        Key values are taken modulo 50 to keep changes gentle.
        Result is clamped between 0 and 65535 (full Unicode range).
        """
        if not key:
            raise ValueError("Key can't be empty – I need numbers to add/subtract!")
        result = []
        for i, ch in enumerate(text):
            code = ord(ch)
            key_val = ord(key[i % len(key)]) % 50   # keep it civilized
            if encrypt:
                new_code = code + key_val
            else:
                new_code = code - key_val
            # Don't let it wander outside Unicode land
            new_code = max(0, min(65535, new_code))
            result.append(chr(new_code))
        return ''.join(result)

    # ------------------------------------------------------------------
    # Utilities – because sometimes you just want raw numbers
    # ------------------------------------------------------------------
    @staticmethod
    def text_to_ascii(text: str):
        """Return a list of ASCII/Unicode code points."""
        return [ord(ch) for ch in text]

    @staticmethod
    def ascii_to_text(codes):
        """Turn a list of integers back into a string."""
        return ''.join(chr(c) for c in codes)

    def display_ascii_table(self, text: str) -> str:
        """
        Returns a formatted table of characters, decimal, binary, and hex.
        (Used by the GUI to show the table nicely.)
        """
        lines = []
        lines.append(f"{'Char':<10} {'ASCII':<10} {'Binary':<16} {'Hex':<8}")
        lines.append("-" * 50)
        for ch in text:
            code = ord(ch)
            # repr() shows escape sequences like '\n' clearly
            lines.append(f"{repr(ch):<10} {code:<10} {bin(code):<16} {hex(code):<8}")
        return "\n".join(lines)


# ------------------------------------------------------------------
# The GUI – because clicking buttons is more fun than typing commands
# ------------------------------------------------------------------
class CryptoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ASCII Cipher Workshop")
        self.root.geometry("750x650")
        self.root.resizable(True, True)

        self.crypto = AsciiCryptographer()

        # --- State variables ---
        self.cipher_type = tk.StringVar(value="1")   # 1=Shift, 2=XOR, 3=Math
        self.mode = tk.StringVar(value="encrypt")
        self.shift_val = tk.IntVar(value=5)
        self.key_str = tk.StringVar()

        self._build_ui()

    def _build_ui(self):
        # Use a notebook (tabs) to separate crypto tools from ASCII inspector
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)

        crypto_tab = ttk.Frame(notebook)
        notebook.add(crypto_tab, text="Encrypt / Decrypt")

        ascii_tab = ttk.Frame(notebook)
        notebook.add(ascii_tab, text="ASCII Inspector")

        self._build_crypto_tab(crypto_tab)
        self._build_ascii_tab(ascii_tab)

    def _build_crypto_tab(self, parent):
        # Row 0: Cipher selection
        ttk.Label(parent, text="Cipher:").grid(row=0, column=0, sticky='w', pady=5)
        cipher_frame = ttk.Frame(parent)
        cipher_frame.grid(row=0, column=1, sticky='w')
        ttk.Radiobutton(cipher_frame, text="Shift", variable=self.cipher_type, value="1").pack(side='left')
        ttk.Radiobutton(cipher_frame, text="XOR", variable=self.cipher_type, value="2").pack(side='left')
        ttk.Radiobutton(cipher_frame, text="ASCII Math", variable=self.cipher_type, value="3").pack(side='left')

        # Row 1: Encrypt / Decrypt
        ttk.Label(parent, text="Operation:").grid(row=1, column=0, sticky='w', pady=5)
        mode_frame = ttk.Frame(parent)
        mode_frame.grid(row=1, column=1, sticky='w')
        ttk.Radiobutton(mode_frame, text="Encrypt", variable=self.mode, value="encrypt").pack(side='left')
        ttk.Radiobutton(mode_frame, text="Decrypt", variable=self.mode, value="decrypt").pack(side='left')

        # Row 2: Shift value (only visible for shift cipher)
        self.shift_frame = ttk.Frame(parent)
        self.shift_frame.grid(row=2, column=0, columnspan=2, sticky='w', pady=5)
        ttk.Label(self.shift_frame, text="Shift amount (1-94):").pack(side='left')
        self.shift_spin = ttk.Spinbox(self.shift_frame, from_=1, to=94, width=5, textvariable=self.shift_val)
        self.shift_spin.pack(side='left', padx=5)

        # Row 3: Key input (for XOR and math ciphers)
        self.key_frame = ttk.Frame(parent)
        self.key_frame.grid(row=3, column=0, columnspan=2, sticky='w', pady=5)
        ttk.Label(self.key_frame, text="Key:").pack(side='left')
        self.key_entry = ttk.Entry(self.key_frame, textvariable=self.key_str, width=30)
        self.key_entry.pack(side='left', padx=5)

        # Row 4: Input text
        ttk.Label(parent, text="Your text:").grid(row=4, column=0, sticky='ne', pady=5)
        self.input_text = tk.Text(parent, height=5, width=70)
        self.input_text.grid(row=4, column=1, pady=5)

        # Row 5: Output text
        ttk.Label(parent, text="Result:").grid(row=5, column=0, sticky='ne', pady=5)
        self.output_display = tk.Text(parent, height=5, width=70, state='disabled')
        self.output_display.grid(row=5, column=1, pady=5)

        # Row 6: ASCII codes of result
        ttk.Label(parent, text="ASCII codes of result:").grid(row=6, column=0, sticky='ne', pady=5)
        self.ascii_display = tk.Text(parent, height=3, width=70, state='disabled')
        self.ascii_display.grid(row=6, column=1, pady=5)

        # Row 7: Buttons
        btn_frame = ttk.Frame(parent)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Run", command=self.run_cipher).pack(side='left', padx=10)
        ttk.Button(btn_frame, text="Clear", command=self.clear_all).pack(side='left', padx=10)

        # Show/hide shift/key depending on cipher type
        self.cipher_type.trace_add('write', self._toggle_key_shift)
        self._toggle_key_shift()

    def _toggle_key_shift(self, *args):
        """Show Shift spinner only for shift cipher, otherwise show Key entry."""
        if self.cipher_type.get() == '1':   # Shift cipher
            self.shift_frame.grid()
            self.key_frame.grid_remove()
        else:                               # XOR or ASCII Math
            self.shift_frame.grid_remove()
            self.key_frame.grid()

    def run_cipher(self):
        text = self.input_text.get("1.0", tk.END).rstrip("\n")
        if not text:
            messagebox.showwarning("Empty input", "Please write some text first.")
            return

        encrypt = (self.mode.get() == "encrypt")
        cipher = self.cipher_type.get()

        try:
            if cipher == '1':
                shift = self.shift_val.get()
                result = self.crypto._shift_cipher(text, shift, encrypt)
            elif cipher == '2':
                key = self.key_str.get()
                if not key:
                    messagebox.showerror("Missing key", "XOR cipher needs a non‑empty key.")
                    return
                result = self.crypto._xor_cipher(text, key, encrypt)
            else:   # '3'
                key = self.key_str.get()
                if not key:
                    messagebox.showerror("Missing key", "ASCII Math cipher needs a key.")
                    return
                result = self.crypto._ascii_math_cipher(text, key, encrypt)

            # Show encrypted/decrypted text
            self.output_display.config(state='normal')
            self.output_display.delete("1.0", tk.END)
            self.output_display.insert(tk.END, result)
            self.output_display.config(state='disabled')

            # Show ASCII codes of the result
            ascii_codes = self.crypto.text_to_ascii(result)
            self.ascii_display.config(state='normal')
            self.ascii_display.delete("1.0", tk.END)
            self.ascii_display.insert(tk.END, str(ascii_codes))
            self.ascii_display.config(state='disabled')

        except Exception as e:
            messagebox.showerror("Error", f"Something broke:\n{e}")

    def clear_all(self):
        """Reset all input/output fields."""
        self.input_text.delete("1.0", tk.END)
        self.output_display.config(state='normal')
        self.output_display.delete("1.0", tk.END)
        self.output_display.config(state='disabled')
        self.ascii_display.config(state='normal')
        self.ascii_display.delete("1.0", tk.END)
        self.ascii_display.config(state='disabled')
        self.key_str.set("")
        self.shift_val.set(5)

    # ------------------------------------------------------------------
    # ASCII Inspector Tab – shows a neat table of any text
    # ------------------------------------------------------------------
    def _build_ascii_tab(self, parent):
        ttk.Label(parent, text="Text to inspect:").grid(row=0, column=0, sticky='w', pady=10)
        self.ascii_input = tk.Text(parent, height=5, width=70)
        self.ascii_input.grid(row=0, column=1, pady=10)

        ttk.Button(parent, text="Generate ASCII Table", command=self.show_ascii_table).grid(
            row=1, column=0, columnspan=2, pady=10
        )

        self.ascii_table_text = tk.Text(parent, height=15, width=80)
        self.ascii_table_text.grid(row=2, column=0, columnspan=2, pady=10)

    def show_ascii_table(self):
        text = self.ascii_input.get("1.0", tk.END).rstrip("\n")
        if not text:
            messagebox.showinfo("No text", "Enter some text to inspect.")
            return
        table = self.crypto.display_ascii_table(text)
        self.ascii_table_text.delete("1.0", tk.END)
        self.ascii_table_text.insert(tk.END, table)


# ------------------------------------------------------------------
# Launch the GUI
# ------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = CryptoApp(root)
    root.mainloop()