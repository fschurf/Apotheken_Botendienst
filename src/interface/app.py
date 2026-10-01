import tkinter as tk
from tkinter import ttk # Importiert das ttk-Modul von tkinter, das erweiterte Widgets für die GUI bereitstellt


root = tk.Tk() # Erstellt das Hauptfenster der Anwendung

root.title("Apotheken-Botendienst")
root.geometry("800x500") # Setzt die Größe des Fensters auf 800x500 Pixel

label = ttk.Label(  # Erstellt ein Label-Widget, das Text anzeigt
    root,
    text="Apotheken-Botendienst"
)

label.pack(pady=20) # Packt das Label-Widget in das Hauptfenster und fügt einen vertikalen Abstand von 20 Pixeln hinzu

root.mainloop() # Startet die Hauptschleife der Anwendung, die auf Ereignisse wartet und die GUI aktualisiert