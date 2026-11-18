import tkinter as tk    # Modul um die GUI zu erstellen
from tkinter import ttk # ttk sorgt für ein moderneres Design der GUI-Elemente
from tkinter import messagebox  # Modul für Dialogfenster
from .customer import create_customer, get_all_customers, delete_kunde, hat_kunde_auftraege
from .area import get_orte_by_plz
from .order import create_order, get_all_orders, delete_order, get_unassigned_orders
from datetime import datetime, date
from .tour import create_tour, get_all_tours, get_tour_details
from .bote import create_bote, get_all_boten, delete_bote
from .apotheke import create_apotheke, get_apotheke, delete_apotheke

from src.routing import load_graph, get_pharmacy_node, get_nearest_road_node, nearest_neighbor, cheapest_insertion, nearest_neighbor_2opt, cheapest_insertion_2opt
from src.visualization import visualize
from src.database import get_connection

import webbrowser
import os

######################################################################   KUNDEN TAB   ##############################################################################

def create_kunden_tab(notebook):
    kunden_tab = ttk.Frame(notebook)
    notebook.add(kunden_tab, text="Kunden")

    ttk.Label(
        kunden_tab,
        text="Kundenverwaltung"
    ).pack(pady=20)

    formular = ttk.Frame(kunden_tab)
    formular.pack(padx=30, pady=10, anchor="nw")

    # Eingabefelder
    ttk.Label(formular, text="Vorname *:").grid(row=0, column=0, sticky="w", pady=5)
    vorname_entry = ttk.Entry(formular, width=30)
    vorname_entry.grid(row=0, column=1, pady=5)

    ttk.Label(formular, text="Nachname *:").grid(row=1, column=0, sticky="w", pady=5)
    nachname_entry = ttk.Entry(formular, width=30)
    nachname_entry.grid(row=1, column=1, pady=5)

    ttk.Label(formular, text="Telefonnummer:").grid(row=2, column=0, sticky="w", pady=5)
    telefon_entry = ttk.Entry(formular, width=30)
    telefon_entry.grid(row=2, column=1, pady=5)

    ttk.Label(formular, text="Straße *:").grid(row=3, column=0, sticky="w", pady=5)
    strasse_entry = ttk.Entry(formular, width=30)
    strasse_entry.grid(row=3, column=1, pady=5)

    ttk.Label(formular, text="Hausnummer *:").grid(row=4, column=0, sticky="w", pady=5)
    hausnummer_entry = ttk.Entry(formular, width=30)
    hausnummer_entry.grid(row=4, column=1, pady=5)

    ttk.Label(formular, text="PLZ *:").grid(row=5, column=0, sticky="w", pady=5)
    plz_entry = ttk.Entry(formular, width=30)
    plz_entry.grid(row=5, column=1, pady=5)

    ttk.Label(formular, text="Ort *:").grid(row=6, column=0, sticky="w", pady=5)
    ort_combo = ttk.Combobox(formular, width=27, state="readonly")
    ort_combo.grid(row=6, column=1, pady=5)

    def lade_orte(event=None):
        plz = plz_entry.get().strip()

        ort_combo.set("")
        ort_combo["values"] = []

        if len(plz) != 5 or not plz.isdigit():
            return

        try:
            orte = get_orte_by_plz(plz)

            ort_combo["values"] = [
                ortsname for ortsid, ortsname in orte
            ]

            if len(orte) == 1:
                ort_combo.current(0)

        except Exception as e:
            messagebox.showerror(
                "Datenbankfehler",
                f"Orte konnten nicht geladen werden:\n{e}"
            )

    # PLZ-Eingabefeld reagiert auf Fokusverlust und Enter-Taste
    plz_entry.bind("<FocusOut>", lade_orte)
    plz_entry.bind("<Return>", lade_orte)

    # Kunden speichern
    def speicher_kunden():
        vorname = vorname_entry.get().strip()
        nachname = nachname_entry.get().strip()
        telefonnummer = telefon_entry.get().strip()
        strasse = strasse_entry.get().strip()
        hausnummer = hausnummer_entry.get().strip()
        plz = plz_entry.get().strip()
        ortsname = ort_combo.get().strip()

        if not all([
            vorname,
            nachname,
            strasse,
            hausnummer,
            plz,
            ortsname
        ]):
            messagebox.showwarning(
                "Fehlende Angaben",
                "Bitte fülle alle Pflichtfelder aus."
            )
            return

        try:
            kundenid = create_customer(
                vorname,
                nachname,
                telefonnummer or None,
                strasse,
                hausnummer,
                plz,
                ortsname
            )

            messagebox.showinfo(
                "Erfolgreich",
                f"Kunde wurde angelegt.\nKundennummer: {kundenid}"
            )

            # Eingabefelder zurücksetzen
            for entry in [
                vorname_entry,
                nachname_entry,
                telefon_entry,
                strasse_entry,
                hausnummer_entry,
                plz_entry
            ]:
                entry.delete(0, tk.END)

            ort_combo.set("")
            ort_combo["values"] = []

        except Exception as e:
            messagebox.showerror(
                "Fehler beim Speichern",
                str(e)
            )

    ttk.Button(
        formular,
        text="Kunden anlegen",
        command=speicher_kunden
    ).grid(row=7, column=1, sticky="e", pady=20)

    ttk.Label(
        formular,
        text="* Markiert Pflichtfelder",
        font=("Arial", 9, "italic"),
        foreground="gray"
    ).grid(row=8, column=0, columnspan=2, sticky="w", pady=(5, 0))

    ttk.Button(
        formular,
        text="Alle Kunden anzeigen",
        command=lambda: open_customer_window(notebook.winfo_toplevel())
    ).grid(row=0, column=2, sticky="w", padx=100, pady=5)


def open_customer_window(root):

    # Neues Fenster öffnen
    window = tk.Toplevel(root)
    window.title("Kundenübersicht")
    window.geometry("1000x500")

    ttk.Label(
        window,
        text="Alle Kunden",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    # Tabelle erstellen
    columns = (
        "kundenid",
        "vorname",
        "nachname",
        "telefonnummer",
        "strasse",
        "hausnummer",
        "plz",
        "ortsname"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    # Spaltenüberschriften
    headings = {
        "kundenid": "Kundennummer",
        "vorname": "Vorname",
        "nachname": "Nachname",
        "telefonnummer": "Telefonnummer",
        "strasse": "Straße",
        "hausnummer": "Hausnummer",
        "plz": "PLZ",
        "ortsname": "Ort"
    }

    for column, heading in headings.items():
        tree.heading(column, text=heading)
        tree.column(column, width=110, anchor="center")

    tree.pack(fill="both", expand=True, padx=15, pady=10)

    # Scrollbar
    scrollbar = ttk.Scrollbar(
        window,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    # Kunden löschen
    def loesch_kunde():

        auswahl = tree.selection()

        if not auswahl:
            messagebox.showwarning(
                "Keine Auswahl",
                "Bitte wähle zuerst einen Kunden aus.",
                parent=window
            )
            return

        # Kundennummer aus der ausgewählten Tabellenzeile auslesen
        ausgewaehlter_eintrag = auswahl[0]
        werte = tree.item(ausgewaehlter_eintrag, "values")
        kundenid = int(werte[0])

        if hat_kunde_auftraege(kundenid):
            messagebox.showwarning(
                "Löschen nicht möglich",
                f"Der Kunde {kundenid} kann nicht gelöscht werden, "
                "da noch Lieferaufträge für ihn bestehen."
            )
            return

        # Sicherheitsabfrage
        bestaetigung = messagebox.askyesno(
            "Kunden löschen",
            f"Möchtest du den Kunden {kundenid} wirklich löschen?",
            parent=window
        )

        if not bestaetigung:
            return

        try:
            geloescht = delete_kunde(kundenid)

            if geloescht == 1:
                tree.delete(ausgewaehlter_eintrag)

                messagebox.showinfo(
                    "Erfolgreich",
                    f"Kunde {kundenid} wurde gelöscht.",
                    parent=window
                )
            else:
                messagebox.showwarning(
                    "Nicht gefunden",
                    "Der Kunde konnte nicht gefunden werden.",
                    parent=window
                )

        except Exception as e:
            messagebox.showerror(
                "Fehler",
                f"Kunde konnte nicht gelöscht werden:\n{e}",
                parent=window
            )

    ttk.Button(
            window,
            text="Ausgewählten Kunden löschen",
            command=loesch_kunde
        ).pack(pady=10)

    # Kunden aus Datenbank laden
    try:
        customers = get_all_customers()

        for customer in customers:
            tree.insert("", tk.END, values=customer)

    except Exception as e:
        messagebox.showerror(
            "Fehler",
            f"Kunden konnten nicht geladen werden:\n{e}",
            parent=window
        )

######################################################################   AUFTRAEGE TAB   ##############################################################################

def create_auftraege_tab(notebook):

    auftraege_tab = ttk.Frame(notebook)
    notebook.add(auftraege_tab, text="Aufträge")

    ttk.Label(
        auftraege_tab,
        text="Neuen Lieferauftrag erstellen",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    formular = ttk.Frame(auftraege_tab)
    formular.pack(padx=30, pady=10, anchor="nw")

    # Kundenauswahl
    ttk.Label(
        formular,
        text="Kunde *:"
    ).grid(row=0, column=0, sticky="w", pady=5)

    # Anzeige des Kundennamens -> Kundennummer
    kunden_mapping = {}

    def lade_kunden():
        try:
            kunden = get_all_customers()

            kunden_mapping.clear()

            for kunde in kunden:
                kundenid = kunde[0]
                vorname = kunde[1] or ""
                nachname = kunde[2] or ""

                anzeige = f"{kundenid} - {vorname} {nachname}".strip()
                kunden_mapping[anzeige] = kundenid

            kunden_combo["values"] = list(kunden_mapping.keys())

        except Exception as e:
            messagebox.showerror(
                "Datenbankfehler",
                f"Kunden konnten nicht geladen werden:\n{e}"
            )


    kunden_combo = ttk.Combobox(
        formular,
        width=35,
        state="readonly",
        postcommand=lade_kunden
    )
    kunden_combo.grid(row=0, column=1, pady=5)

    # Auftragsdatum
    ttk.Label(
        formular,
        text="Auftragsdatum *:"
    ).grid(row=1, column=0, sticky="w", pady=5)

    datum_entry = ttk.Entry(formular, width=38)
    datum_entry.grid(row=1, column=1, pady=5)
    datum_entry.insert(0, date.today().strftime("%d-%m-%Y"))  # Standardwert: heutiges Datum

    # Kühlware
    kuehlware_var = tk.BooleanVar(value=False)

    kuehlware_check = ttk.Checkbutton(
        formular,
        text="Kühlware",
        variable=kuehlware_var
    )
    kuehlware_check.grid(
        row=2,
        column=1,
        sticky="w",
        pady=5
    )

    # Auftrag speichern
    def speicher_auftrag():

        kunden_auswahl = kunden_combo.get()
        auftragsdatum = datum_entry.get().strip()
        kuehlware = kuehlware_var.get()

        if not kunden_auswahl or not auftragsdatum:
            messagebox.showwarning(
                "Fehlende Angaben",
                "Bitte wähle einen Kunden aus und gib ein Auftragsdatum an."
            )
            return

        # Datum prüfen
        try:
            auftragsdatum = datetime.strptime(
                auftragsdatum, "%d-%m-%Y"
            ).date()

        except ValueError:
            messagebox.showerror(
                "Ungültiges Datum",
                "Bitte gib das Datum im Format TT-MM-JJJJ ein."
            )
            return

        # Auftrag speichern
        try:
            kundenid = kunden_mapping[kunden_auswahl]

            auftragsid = create_order(
                kundenid,
                auftragsdatum,
                kuehlware
            )

            messagebox.showinfo(
                "Erfolgreich",
                f"Lieferauftrag wurde angelegt.\n"
                f"Auftragsnummer: {auftragsid}"
            )

            # Formular zurücksetzen
            kunden_combo.set("")
            datum_entry.delete(0, tk.END)
            datum_entry.insert(0, date.today().strftime("%d-%m-%Y"))
            kuehlware_var.set(False)

        except Exception as e:
            messagebox.showerror(
                "Fehler beim Speichern",
                str(e)
            )


    ttk.Button(
        formular,
        text="Lieferauftrag anlegen",
        command=speicher_auftrag
    ).grid(row=3, column=1, sticky="e", pady=20)

    ttk.Label(
        formular,
        text="* Markiert Pflichtfelder",
        font=("Arial", 9, "italic"),
        foreground="gray"
    ).grid(row=4, column=0, columnspan=2, sticky="w")

    ttk.Button(
            formular,
            text="Alle Aufträge anzeigen",
            command=lambda: open_order_window(notebook.winfo_toplevel())
        ).grid(row=0, column=2, sticky="w", padx=100, pady=5)
    
    
def open_order_window(root):

    # Neues Fenster öffnen
    window = tk.Toplevel(root)
    window.title("Auftragsübersicht")
    window.geometry("1000x500")

    ttk.Label(
        window,
        text="Alle Aufträge",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    # Tabelle erstellen
    columns = (
        "auftragsid",
        "kundenname",
        "auftragsdatum",
        "kuehlware",
        "zugestellt"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    # Spaltenüberschriften
    headings = {
        "auftragsid": "Auftragsnummer",
        "kundenname": "Kunde",
        "auftragsdatum": "Auftragsdatum",
        "kuehlware": "Kühlware",
        "zugestellt": "Zugestellt"
    }

    for column, heading in headings.items():
        tree.heading(column, text=heading)
        tree.column(column, width=110, anchor="center")

    tree.pack(fill="both", expand=True, padx=15, pady=10)

    # Scrollbar
    scrollbar = ttk.Scrollbar(
        window,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    # Auftrag löschen
    def loesche_auftrag():

        auswahl = tree.selection()

        if not auswahl:
            messagebox.showwarning(
                "Keine Auswahl",
                "Bitte wähle zuerst einen Auftrag aus.",
                parent=window
            )
            return

        # Auftragsnummer aus der ausgewählten Tabellenzeile auslesen
        ausgewaehlter_eintrag = auswahl[0]
        werte = tree.item(ausgewaehlter_eintrag, "values")
        auftragsid = int(werte[0])

        # Sicherheitsabfrage
        bestaetigung = messagebox.askyesno(
            "Auftrag löschen",
            f"Möchtest du den Auftrag {auftragsid} wirklich löschen?",
            parent=window
        )

        if not bestaetigung:
            return

        try:
            geloescht = delete_order(auftragsid)

            if geloescht == 1:
                tree.delete(ausgewaehlter_eintrag)

                messagebox.showinfo(
                    "Erfolgreich",
                    f"Auftrag {auftragsid} wurde gelöscht.",
                    parent=window
                )
            else:
                messagebox.showwarning(
                    "Nicht gefunden",
                    "Der Auftrag konnte nicht gefunden werden.",
                    parent=window
                )

        except Exception as e:
            messagebox.showerror(
                "Fehler",
                f"Auftrag konnte nicht gelöscht werden:\n{e}",
                parent=window
            )

    ttk.Button(
        window,
        text="Ausgewählten Auftrag löschen",
        command=loesche_auftrag
    ).pack(pady=10)

    # Aufträge aus Datenbank laden
    try:
        orders = get_all_orders()

        for order in orders:
            tree.insert("", tk.END, values=order)

    except Exception as e:
        messagebox.showerror(
            "Fehler",
            f"Aufträge konnten nicht geladen werden:\n{e}",
            parent=window
        )

######################################################################   TOUREN TAB   ##############################################################################

def create_touren_tab(notebook):
    touren_tab = ttk.Frame(notebook)
    notebook.add(touren_tab, text="Touren")

    ttk.Label(
        touren_tab,
        text="Tourenplanung"
    ).pack(pady=20)

    # Frame für die Buttons
    button_frame = ttk.Frame(touren_tab)
    button_frame.pack(padx=30, pady=10, anchor="nw")

    ttk.Button(
        button_frame,
        text="Tour erstellen",
        command=lambda: open_create_tour_window(
            notebook.winfo_toplevel()
        )
    ).grid(row=0, column=0, padx=5)

    ttk.Button(
        button_frame,
        text="Alle Touren anzeigen",
        command=lambda: open_tour_window(
            notebook.winfo_toplevel()
        )
    ).grid(row=0, column=1, padx=500)


def open_create_tour_window(root):

    window = tk.Toplevel(root)
    window.title("Tour erstellen")
    window.geometry("600x550")

    # Lieferdatum
    ttk.Label(
        window,
        text="Lieferdatum (TT-MM-JJJJ):"
    ).pack(pady=(15, 5))

    datum_entry = ttk.Entry(window, width=25)
    datum_entry.pack()

    datum_entry.insert(0, date.today().strftime("%d-%m-%Y"))

    # Boten laden
    ttk.Label(
        window,
        text="Boten auswählen:"
    ).pack(pady=(15, 5))

    boten = get_all_boten()

    boten_mapping = {}

    for botenid, vorname, nachname in boten:
        boten_mapping[f"{vorname} {nachname}"] = botenid

    boten_combo = ttk.Combobox(
        window,
        state="readonly",
        values=list(boten_mapping.keys()),
        width=30
    )
    boten_combo.pack()

    # Aufträge laden (nur nicht zugeordnete)
    ttk.Label(
        window,
        text="Lieferaufträge auswählen:"
    ).pack(pady=(15, 5))

    auftraege = get_unassigned_orders()

    auftrag_listbox = tk.Listbox(
        window,
        selectmode=tk.MULTIPLE,
        width=75,
        height=12,
        exportselection=False
    )
    auftrag_listbox.pack(padx=10, pady=5)

    for auftragsid, kundenname, auftragsdatum, kuehlware in auftraege:

        kuehltext = "Kühlware" if kuehlware else "Keine Kühlware"

        anzeige = (
            f"Auftrag {auftragsid} | "
            f"{kundenname} | "
            f"{auftragsdatum} | "
            f"{kuehltext}"
        )

        auftrag_listbox.insert(tk.END, anzeige)

    # Tour speichern
    def speichere_tour():

        # Datum prüfen
        try:
            lieferdatum = datetime.strptime(
                datum_entry.get().strip(),
                "%d-%m-%Y"
            ).date()
        except ValueError:
            messagebox.showerror(
                "Ungültiges Datum",
                "Bitte gib ein gültiges Datum im Format TT-MM-JJJJ ein."
            )
            return

        # Boten prüfen
        botenname = boten_combo.get()

        if not botenname:
            messagebox.showwarning(
                "Fehlende Auswahl",
                "Bitte wähle einen Boten aus."
            )
            return

        botenid = boten_mapping[botenname]

        # Aufträge prüfen
        ausgewaehlte_indices = auftrag_listbox.curselection()

        if not ausgewaehlte_indices:
            messagebox.showwarning(
                "Keine Aufträge ausgewählt",
                "Bitte wähle mindestens einen Lieferauftrag aus."
            )
            return

        auftragsids = [
            auftraege[index][0]
            for index in ausgewaehlte_indices
        ]

        # Tour in Datenbank speichern
        try:
            tourid = create_tour(
                lieferdatum,
                botenid,
                auftragsids
            )

            messagebox.showinfo(
                "Erfolg",
                f"Tour {tourid} wurde erfolgreich erstellt."
            )

            window.destroy()

        except Exception as e:
            messagebox.showerror(
                "Fehler",
                f"Die Tour konnte nicht erstellt werden:\n{e}"
            )

    ttk.Button(
        window,
        text="Tour speichern",
        command=speichere_tour
    ).pack(pady=20)


def open_tour_window(root):

    window = tk.Toplevel(root)
    window.title("Alle Touren")
    window.geometry("850x450")

    # Tabellenüberschriften
    columns = (
        "tourid",
        "lieferdatum",
        "botenname",
        "anzahl_auftraege",
        "beendet"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
        height=15,
        selectmode="browse"
    )

    tree.heading("tourid", text="Tournummer")
    tree.heading("lieferdatum", text="Lieferdatum")
    tree.heading("botenname", text="Bote")
    tree.heading("anzahl_auftraege", text="Anzahl Aufträge")
    tree.heading("beendet", text="Status")

    tree.column("tourid", width=100, anchor="center")
    tree.column("lieferdatum", width=130, anchor="center")
    tree.column("botenname", width=180)
    tree.column("anzahl_auftraege", width=130, anchor="center")
    tree.column("beendet", width=120, anchor="center")

    tree.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    # Scrollbar
    scrollbar = ttk.Scrollbar(
        window,
        orient="vertical",
        command=tree.yview
    )
    scrollbar.pack(side="right", fill="y")

    tree.configure(yscrollcommand=scrollbar.set)

    # Touren aus Datenbank laden
    def lade_touren(zeige_meldung=False):

        for eintrag in tree.get_children():
            tree.delete(eintrag)

        try:
            touren = get_all_tours()

            for tourid, lieferdatum, botenname, beendet, anzahl in touren:

                status = "Beendet" if beendet else "Offen"

                tree.insert(
                    "",
                    tk.END,
                    iid=str(tourid),
                    values=(
                        tourid,
                        lieferdatum.strftime("%d-%m-%Y"),
                        botenname,
                        anzahl,
                        status
                    )
                )
            
            if zeige_meldung:
                messagebox.showinfo(
                    "Aktualisiert",
                    "Die Tourenübersicht wurde aktualisiert."
                )

                window.lift()
                window.focus_force()

        except Exception as e:
            messagebox.showerror(
                "Fehler",
                f"Die Touren konnten nicht geladen werden:\n{e}"
            )

    lade_touren()

    # Tour auswählen
    def waehle_tour():

        auswahl = tree.selection()

        if not auswahl:
            messagebox.showwarning(
                "Keine Auswahl",
                "Bitte wähle zuerst eine Tour aus."
            )
            return

        tourid = int(auswahl[0])

        open_tour_orders_window(window, tourid)

    # Buttons
    ttk.Button(
        window,
        text="Tour auswählen",
        command=waehle_tour
    ).pack(pady=10)

    ttk.Button(
        window,
        text="Aktualisieren",
        command=lambda: lade_touren(zeige_meldung=True)
    ).pack(pady=5)


def open_tour_orders_window(root, tourid):

    window = tk.Toplevel(root)
    window.title(f"Aufträge der Tour {tourid}")
    window.geometry("1100x450")

    ttk.Label(
        window,
        text=f"Lieferaufträge der Tour {tourid}",
        font=("Arial", 14, "bold")
    ).pack(pady=10)

    
    # Auswahl des Routingalgorithmus
    ttk.Label(
        window,
        text="Routingalgorithmus:"
    ).pack(pady=(10, 2))

    algorithm_var = tk.StringVar(value="Nearest Neighbor")

    algorithm_box = ttk.Combobox(
        window,
        textvariable=algorithm_var,
        values=[
            "Nearest Neighbor",
            "Cheapest Insertion",
            "Nearest Neighbor + 2-Opt",
            "Cheapest Insertion + 2-Opt"
        ],
        state="readonly",
        width=25
    )
    algorithm_box.pack(pady=5)

    # Route berechnen und Karte öffnen
    def zeige_route():
        try:
            output_file = berechne_tour_route(
                tourid,
                algorithm_var.get()
            )

            webbrowser.open_new_tab(
                "file://" + os.path.realpath(output_file)
            )

        except Exception as e:
            messagebox.showerror(
                "Routingfehler",
                f"Die Route konnte nicht berechnet werden:\n{e}",
                parent=window
            )

    ttk.Button(
        window,
        text="Route berechnen und anzeigen",
        command=zeige_route
    ).pack(pady=10)


    columns = (
        "auftragsid",
        "vorname",
        "nachname",
        "strasse",
        "hausnummer",
        "plz",
        "ortsname",
        "kuehlware",
        "zugestellt"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
        height=15
    )

    headings = {
        "auftragsid": "Auftragsnummer",
        "vorname": "Vorname",
        "nachname": "Nachname",
        "strasse": "Straße",
        "hausnummer": "Hausnummer",
        "plz": "PLZ",
        "ortsname": "Ort",
        "kuehlware": "Kühlware",
        "zugestellt": "Zugestellt"
    }

    for column, heading in headings.items():
        tree.heading(column, text=heading)

    tree.column("auftragsid", width=100, anchor="center")
    tree.column("vorname", width=100)
    tree.column("nachname", width=120)
    tree.column("strasse", width=140)
    tree.column("hausnummer", width=90, anchor="center")
    tree.column("plz", width=70, anchor="center")
    tree.column("ortsname", width=120)
    tree.column("kuehlware", width=90, anchor="center")
    tree.column("zugestellt", width=90, anchor="center")

    tree.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    # Scrollbar
    scrollbar = ttk.Scrollbar(
        window,
        orient="vertical",
        command=tree.yview
    )
    scrollbar.pack(side="right", fill="y")

    tree.configure(yscrollcommand=scrollbar.set)

    # Aufträge laden
    try:
        auftraege = get_tour_details(tourid)

        for (
            auftragsid,
            vorname,
            nachname,
            strasse,
            hausnummer,
            plz,
            ortsname,
            kuehlware,
            zugestellt,
            adresseid
        ) in auftraege:

            tree.insert(
                "",
                tk.END,
                values=(
                    auftragsid,
                    vorname or "",
                    nachname,
                    strasse,
                    hausnummer,
                    plz,
                    ortsname,
                    "Ja" if kuehlware else "Nein",
                    "Ja" if zugestellt else "Nein"
                )
            )

    except Exception as e:
        messagebox.showerror(
            "Fehler",
            f"Die Aufträge konnten nicht geladen werden:\n{e}",
            parent=window
        )


def berechne_tour_route(tourid, algorithm_name):
    with get_connection() as conn:

        # Aufträge der ausgewählten Tour laden
        auftraege = get_tour_details(tourid)

        if not auftraege:
            raise ValueError(
                "Diese Tour enthält keine Lieferaufträge."
            )

        # Straßennetz laden
        graph = load_graph()

        # Startknoten der Apotheke ermitteln
        start_node = get_pharmacy_node(conn)

        # Lieferstopps vorbereiten
        stop_data = []
        stops = []

        for auftrag in auftraege:
            adresseid = auftrag[9]

            node_id = get_nearest_road_node(
                conn, adresseid
            )

            stops.append(node_id)

            stop_data.append({
                "adresseid": adresseid,
                "node_id": node_id
            })

        # Gewählten Routingalgorithmus ausführen
        if algorithm_name == "Nearest Neighbor":
            tour, full_route, total_distance = nearest_neighbor(
                graph, start_node, stops
            )

        elif algorithm_name == "Nearest Neighbor + 2-Opt":
            tour, full_route, total_distance = nearest_neighbor_2opt(
                graph, start_node, stops
            )

        elif algorithm_name == "Cheapest Insertion":
            tour, full_route, total_distance = cheapest_insertion(
                graph, start_node, stops
            )

        elif algorithm_name == "Cheapest Insertion + 2-Opt":
            tour, full_route, total_distance = cheapest_insertion_2opt(
                graph, start_node, stops
            )

        else:
            raise ValueError("Unbekannter Routingalgorithmus.")

        # Karte erstellen
        output_file = os.path.abspath(
            f"tour_{tourid}_{algorithm_name.lower().replace(' ', '_')}.html"
        )

        visualize(
            conn=conn,
            full_route=full_route,
            tour=tour,
            output_file=output_file,
            stop_data=stop_data,
            total_distance=total_distance,
            algorithm_name=algorithm_name
        )

        return output_file


######################################################################   BOTEN TAB   ##############################################################################

def create_boten_tab(notebook):
    boten_tab = ttk.Frame(notebook)
    notebook.add(boten_tab, text="Boten")

    ttk.Label(
        boten_tab,
        text="Botenverwaltung"
    ).pack(pady=20)

    formular = ttk.Frame(boten_tab)
    formular.pack(padx=30, pady=10, anchor="nw")

    # Eingabefelder
    ttk.Label(formular, text="Vorname *:").grid(row=0, column=0, sticky="w", pady=5)
    vorname_entry = ttk.Entry(formular, width=30)
    vorname_entry.grid(row=0, column=1, pady=5)

    ttk.Label(formular, text="Nachname *:").grid(row=1, column=0, sticky="w", pady=5)
    nachname_entry = ttk.Entry(formular, width=30)
    nachname_entry.grid(row=1, column=1, pady=5)

    # Kunden speichern
    def speicher_boten():
        vorname = vorname_entry.get().strip()
        nachname = nachname_entry.get().strip()

        if not all([
            vorname,
            nachname
        ]):
            messagebox.showwarning(
                "Fehlende Angaben",
                "Bitte fülle alle Pflichtfelder aus."
            )
            return

        try:
            botenid = create_bote(
                vorname,
                nachname,
            )

            messagebox.showinfo(
                "Erfolgreich",
                f"Bote wurde angelegt.\nBotennummer: {botenid}"
            )

            # Eingabefelder zurücksetzen
            for entry in [
                vorname_entry,
                nachname_entry
            ]:
                entry.delete(0, tk.END)


        except Exception as e:
            messagebox.showerror(
                "Fehler beim Speichern",
                str(e)
            )

    ttk.Button(
        formular,
        text="Boten anlegen",
        command=speicher_boten
    ).grid(row=7, column=1, sticky="e", pady=20)

    ttk.Label(
        formular,
        text="* Markiert Pflichtfelder",
        font=("Arial", 9, "italic"),
        foreground="gray"
    ).grid(row=8, column=0, columnspan=2, sticky="w", pady=(5, 0))

    ttk.Button(
        formular,
        text="Alle Boten anzeigen",
        command=lambda: open_boten_window(notebook.winfo_toplevel())
    ).grid(row=0, column=2, sticky="w", padx=100, pady=5)


def open_boten_window(root):

    # Neues Fenster öffnen
    window = tk.Toplevel(root)
    window.title("Botenübersicht")
    window.geometry("1000x500")

    ttk.Label(
        window,
        text="Alle Boten",
        font=("Arial", 16, "bold")
    ).pack(pady=15)

    # Tabelle erstellen
    columns = (
        "botenid",
        "vorname",
        "nachname"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    # Spaltenüberschriften
    headings = {
        "botenid": "Botennummer",
        "vorname": "Vorname",
        "nachname": "Nachname"
    }

    for column, heading in headings.items():
        tree.heading(column, text=heading)
        tree.column(column, width=110, anchor="center")

    tree.pack(fill="both", expand=True, padx=15, pady=10)

    # Scrollbar
    scrollbar = ttk.Scrollbar(
        window,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    # Boten löschen
    def loesch_boten():

        auswahl = tree.selection()

        if not auswahl:
            messagebox.showwarning(
                "Keine Auswahl",
                "Bitte wähle zuerst einen Boten aus.",
                parent=window
            )
            return

        # Botennummer aus der ausgewählten Tabellenzeile auslesen
        ausgewaehlter_eintrag = auswahl[0]
        werte = tree.item(ausgewaehlter_eintrag, "values")
        botenid = int(werte[0])


        # Sicherheitsabfrage
        bestaetigung = messagebox.askyesno(
            "Boten löschen",
            f"Möchtest du den Boten {botenid} wirklich löschen?",
            parent=window
        )

        if not bestaetigung:
            return

        try:
            geloescht = delete_bote(botenid)

            if geloescht == 1:
                tree.delete(ausgewaehlter_eintrag)

                messagebox.showinfo(
                    "Erfolgreich",
                    f"Bote {botenid} wurde gelöscht.",
                    parent=window
                )
            else:
                messagebox.showwarning(
                    "Nicht gefunden",
                    "Der Bote konnte nicht gefunden werden.",
                    parent=window
                )

        except Exception as e:
            messagebox.showerror(
                "Fehler",
                f"Bote konnte nicht gelöscht werden:\n{e}",
                parent=window
            )

    ttk.Button(
            window,
            text="Ausgewählten Boten löschen",
            command=loesch_boten
        ).pack(pady=10)

    # Kunden aus Datenbank laden
    try:
        boten = get_all_boten()

        for bote in boten:
            tree.insert("", tk.END, values=bote)

    except Exception as e:
        messagebox.showerror(
            "Fehler",
            f"Boten konnten nicht geladen werden:\n{e}",
            parent=window
        )

######################################################################   APOTHEKEN TAB   ##############################################################################

def create_apotheke_tab(notebook):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text="Apotheke")

    # Dieser Bereich wird je nach Datenbankinhalt neu aufgebaut
    inhalt = ttk.Frame(frame)
    inhalt.grid(row=0, column=0, padx=20, pady=20, sticky="nw")

    def zeig_apotheke():
        # Vorhandene Widgets entfernen
        for widget in inhalt.winfo_children():
            widget.destroy()

        try:
            apotheke = get_apotheke()

        except Exception as e:
            messagebox.showerror(
                "Fehler",
                f"Apothekendaten konnten nicht geladen werden:\n{e}"
            )
            return

        # Wenn bereits eine Apotheke vorhanden ist
        if apotheke is not None:
            name, strasse, hausnummer, plz, ortsname = apotheke

            ttk.Label(
                inhalt,
                text="Gespeicherte Apotheke",
                font=("Arial", 16, "bold")
            ).grid(row=0, column=0, columnspan=2, pady=15, sticky="w")

            daten = [
                ("Name:", name),
                ("Straße:", strasse),
                ("Hausnummer:", hausnummer),
                ("PLZ:", plz),
                ("Ort:", ortsname)
            ]

            for zeile, (bezeichnung, wert) in enumerate(daten, start=1):
                ttk.Label(
                    inhalt,
                    text=bezeichnung,
                    font=("Arial", 10, "bold")
                ).grid(row=zeile, column=0, padx=10, pady=6, sticky="w")

                ttk.Label(
                    inhalt,
                    text=str(wert)
                ).grid(row=zeile, column=1, padx=10, pady=6, sticky="w")

                # Apotheke löschen
            def loesche_apotheke():
                bestaetigung = messagebox.askyesno(
                    "Apotheke löschen",
                    "Möchtest du die gespeicherte Apotheke wirklich löschen?"
                )

                if not bestaetigung:
                    return

                try:
                    geloescht = delete_apotheke()

                    if geloescht == 1:
                        messagebox.showinfo(
                            "Erfolg",
                            "Die Apotheke wurde gelöscht."
                        )

                        # Formular wieder anzeigen
                        zeig_apotheke()

                    else:
                        messagebox.showwarning(
                            "Hinweis",
                            "Es wurde keine Apotheke gefunden."
                        )

                except Exception as e:
                    messagebox.showerror(
                        "Fehler",
                        f"Apotheke konnte nicht gelöscht werden:\n{e}"
                    )

            ttk.Button(
                inhalt,
                text="Apotheke löschen",
                command=loesche_apotheke
            ).grid(
                row=len(daten) + 1,
                column=0,
                columnspan=2,
                pady=20
            )

            return

        # Wenn noch keine Apotheke vorhanden ist: Formular anzeigen
        ttk.Label(
            inhalt,
            text="Apotheke anlegen",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=15, sticky="w")

        felder = [
            "Name",
            "Straße",
            "Hausnummer",
            "PLZ",
            "Ort"
        ]

        entries = {}

        for zeile, feld in enumerate(felder, start=1):
            ttk.Label(
                inhalt,
                text=feld + ":"
            ).grid(row=zeile, column=0, padx=10, pady=8, sticky="w")

            if feld == "Ort":
                entry = ttk.Combobox(
                    inhalt,
                    state="readonly",
                    width=27
                )
            else:
                entry = ttk.Entry(inhalt, width=30)

            entry.grid(row=zeile, column=1, padx=10, pady=8)
            entries[feld] = entry

        # Orte anhand der PLZ laden
        def lade_orte(event=None):
            plz = entries["PLZ"].get().strip()

            ort_entry = entries["Ort"]
            ort_entry.set("")
            ort_entry["values"] = []

            if len(plz) != 5 or not plz.isdigit():
                return

            try:
                orte = get_orte_by_plz(plz)
                ort_entry["values"] = [ort[1] for ort in orte]

                if len(orte) == 1:
                    ort_entry.set(orte[0][1])

            except Exception as e:
                messagebox.showerror(
                    "Fehler",
                    f"Orte konnten nicht geladen werden:\n{e}"
                )

        entries["PLZ"].bind("<FocusOut>", lade_orte)
        entries["PLZ"].bind("<Return>", lade_orte)

        # Apotheke speichern
        def speicher_apotheke():
            name = entries["Name"].get().strip()
            strasse = entries["Straße"].get().strip()
            hausnummer = entries["Hausnummer"].get().strip()
            plz = entries["PLZ"].get().strip()
            ortsname = entries["Ort"].get().strip()

            if not all([name, strasse, hausnummer, plz, ortsname]):
                messagebox.showwarning(
                    "Fehlende Angaben",
                    "Bitte fülle alle Felder aus."
                )
                return

            if len(plz) != 5 or not plz.isdigit():
                messagebox.showwarning(
                    "Ungültige PLZ",
                    "Die PLZ muss aus genau fünf Ziffern bestehen."
                )
                return

            try:
                create_apotheke(
                    name,
                    strasse,
                    hausnummer,
                    plz,
                    ortsname
                )

                messagebox.showinfo(
                    "Erfolg",
                    "Die Apotheke wurde erfolgreich gespeichert."
                )

                # Formular durch Apothekenanzeige ersetzen
                zeig_apotheke()

            except Exception as e:
                messagebox.showerror(
                    "Fehler",
                    str(e)
                )

        ttk.Button(
            inhalt,
            text="Apotheke speichern",
            command=speicher_apotheke
        ).grid(
            row=len(felder) + 1,
            column=0,
            columnspan=2,
            pady=20
        )

    # Beim Öffnen des Tabs automatisch Datenbank prüfen
    zeig_apotheke()

######################################################################   MAIN   ##############################################################################

def main():
    root = tk.Tk()
    root.title("Apotheken-Botendienst")
    root.geometry("800x500")

    notebook = ttk.Notebook(root)   # Reiter-Widget erstellen
    notebook.pack(fill="both", expand=True)

    create_apotheke_tab(notebook)
    create_kunden_tab(notebook)
    create_auftraege_tab(notebook)
    create_touren_tab(notebook)
    create_boten_tab(notebook)
    

    root.mainloop()


if __name__ == "__main__":
    main()