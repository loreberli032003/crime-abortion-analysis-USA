# -*- coding: utf-8 -*-
"""
Analisi empirica su crimine e aborto negli USA
Grafici dinamici con input da console 
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

print(">>> VERSIONE LINEE + ALIAS (nessuno scatter) <<<")
print("Sto eseguendo il file:", os.path.abspath(__file__))

# =========================
# 1. CONFIGURAZIONE FILE
# =========================

CRIME_FILE = "dati_crimini_USA.csv"
ABORT_FILE = "dati_aborti_USA.csv"   # se il nome è diverso, cambialo qui

# =========================
# 2. LETTURA E PULIZIA COLONNE
# =========================

crime = pd.read_csv(CRIME_FILE, encoding="latin1")
abortion = pd.read_csv(ABORT_FILE, encoding="latin1")

def clean_cols(cols):
    """
    Pulisce i nomi delle colonne:
    - tutto minuscolo
    - toglie spazi e a capo
    - sostituisce spazi/virgole/%/()- con underscore
    - elimina underscore doppi e agli estremi
    """
    cleaned = []
    for c in cols:
        c2 = c.replace("\r", " ").replace("\n", " ")
        c2 = c2.strip().lower()
        for ch in [" ", ",", "%", "(", ")", "-"]:
            c2 = c2.replace(ch, "_")
        while "__" in c2:
            c2 = c2.replace("__", "_")
        c2 = c2.strip("_")
        cleaned.append(c2)
    return cleaned

crime.columns = clean_cols(crime.columns)
abortion.columns = clean_cols(abortion.columns)

print("Colonne crime:", crime.columns.tolist())
print("Colonne abortion:", abortion.columns.tolist())

# Nomi logici delle colonne (dopo la pulizia)
YEAR_COL = "year"
CRIME_DEFAULT = "data.rates.violent.all"    # tasso reati violenti totali
ABORT_RATE_COL = "abortion_rate_residents"  # tasso aborto (residenti)

# =========================
# 3. SISTEMO I TIPI DI DATO
# =========================

# Year numerico
crime[YEAR_COL] = pd.to_numeric(crime[YEAR_COL], errors="coerce")
abortion[YEAR_COL] = pd.to_numeric(abortion[YEAR_COL], errors="coerce")

crime = crime.dropna(subset=[YEAR_COL])
abortion = abortion.dropna(subset=[YEAR_COL])

crime[YEAR_COL] = crime[YEAR_COL].astype(int)
abortion[YEAR_COL] = abortion[YEAR_COL].astype(int)

# 🔹 PARSING CORRETTO DEI VALORI DI ABORTO (es. "16.01.00" → 16.01)
def parse_rate_value(x):
    """
    Trasforma stringhe tipo '27.07.00' in numeri float (27.07).
    """
    s = str(x).replace("\xa0", "").strip()
    if s == "" or s.lower() == "nan":
        return np.nan
    # tiene solo cifre e punti
    s = "".join(ch for ch in s if (ch.isdigit() or ch == "."))
    if s == "":
        return np.nan
    # se ci sono 2 o più punti, tiene solo la prima parte decimale
    if s.count(".") > 1:
        parts = s.split(".")
        s = parts[0] + "." + parts[1]
    try:
        return float(s)
    except ValueError:
        return np.nan

# parsing della colonna di aborto
if ABORT_RATE_COL in abortion.columns:
    abortion[ABORT_RATE_COL] = abortion[ABORT_RATE_COL].map(parse_rate_value)

# Tutte le colonne dei tassi crime "data.rates..." numeriche
for col in crime.columns:
    if col.startswith("data.rates"):
        crime[col] = pd.to_numeric(crime[col], errors="coerce")

print("\nTipi di dato dopo la conversione:")
print("crime[year]:   ", crime[YEAR_COL].dtype)
print("abortion[year]:", abortion[YEAR_COL].dtype)
print("abortion[abortion_rate_residents]:", abortion[ABORT_RATE_COL].dtype)
print("Valori NON NaN in abortion_rate_residents:",
      abortion[ABORT_RATE_COL].notna().sum())

# =========================
# 4. MERGE E AGGREGAZIONE PER ANNO
# =========================

crime = crime.sort_values(YEAR_COL)
abortion = abortion.sort_values(YEAR_COL)

# Merge per anno (crime per stato, aborto uguale per tutti gli stati)
df = crime.merge(abortion, on=YEAR_COL, how="inner")

print("\nAnni nel df (stato-anno):", df[YEAR_COL].min(), "-", df[YEAR_COL].max())

# Costruisco un dataframe aggregato PER ANNO (media sui 50 stati)
crime_rate_cols = [c for c in df.columns if c.startswith("data.rates")]
cols_to_agg = crime_rate_cols + [ABORT_RATE_COL]

df_year = df.groupby(YEAR_COL, as_index=False)[cols_to_agg].mean()

# Lag di 18 anni sull'abortion rate
df_year["abortion_rate_lag18"] = df_year[ABORT_RATE_COL].shift(18)

print("\nAnni disponibili nel dataframe annuale:",
      df_year[YEAR_COL].min(), "-", df_year[YEAR_COL].max())
print("Colonne in df_year:", df_year.columns.tolist())
print("Osservazioni non NaN in abortion_rate_residents:",
      df_year[ABORT_RATE_COL].notna().sum())
print("Osservazioni non NaN in abortion_rate_lag18:",
      df_year["abortion_rate_lag18"].notna().sum())

# =========================
# 4bis. ALIAS PER I NOMI DELLE VARIABILI DI CRIME
# =========================

ALIAS_CRIME = {
    "data.rates.property.all":      "prop_all",
    "data.rates.property.burglary": "burglary",
    "data.rates.property.larceny":  "larceny",
    "data.rates.property.motor":    "motor",
    "data.rates.violent.all":       "violent",
    "data.rates.violent.assault":   "assault",
    "data.rates.violent.murder":    "murder",
    "data.rates.violent.rape":      "rape",
    "data.rates.violent.robbery":   "robbery",
}

def resolve_crime_var(user_input: str) -> str:
    """
    Converte quello che scrivo da console nel nome colonna vero.
    - ""  -> default CRIME_DEFAULT
    - nome colonna intero (data.rates....) -> lo usa così com'è
    - alias (es. 'robbery') -> lo mappa alla colonna giusta
    """
    user_input = user_input.strip()
    if user_input == "":
        return CRIME_DEFAULT # Se l’utente non inserisce niente, usa il valore predefinito

    # se è già un nome colonna valido
    if user_input in crime_rate_cols:
        return user_input

    # se è un alias, cerco il full name
    for full, alias in ALIAS_CRIME.items():
        if user_input == alias:
            return full

    # se arrivo qui, non ho trovato niente
    raise ValueError(f"Variabile o alias '{user_input}' non riconosciuto.")

# =========================
# 5. LOOP DEL MENU
# =========================

while True:
    print("\n=== Analisi crime & abortion (USA) ===")
    print("0) Esci")
    print("1) Grafico del crime rate medio nel tempo (media sui 50 stati)")
    print("2) Grafico dell'abortion rate nel tempo")
    print("3) Grafico DINAMICO: crime rate e abortion_rate_lag18 nel tempo")
    
    scelta = input("Scegli un'opzione (0/1/2/3): ").strip()
    
    if scelta == "0":
        print("Uscita dal programma.")
        break  # esce dal while
    
    # Chiedo l'intervallo anni ogni volta
    try:
        anno_min = int(input("Anno minimo (es. 1973): ").strip())
        anno_max = int(input("Anno massimo (es. 2010): ").strip())
    except ValueError:
        print("Inserisci anni validi (numeri interi).")
        continue
    
    df_sel = df_year[(df_year[YEAR_COL] >= anno_min) & (df_year[YEAR_COL] <= anno_max)]
    
    if df_sel.empty:
        print("Nessun dato nell'intervallo scelto, controlla gli anni.")
        continue  # torna al menu senza crashare
    
    # ====== OPZIONE 1: CRIME RATE MEDIO ======
    if scelta == "1":
        print("\nVariabili di crime disponibili (alias -> nome colonna):")
        for full in crime_rate_cols:
            alias = ALIAS_CRIME.get(full, "")
            if alias:
                print(f" - {alias:10s} ({full})") # Stampa alias in una colonna larga 10 caratteri, poi il nome completo

            else:
                print(f" - {full}")
        
        crime_input = input(
            f"\nInserisci alias o nome completo "
            f"(default: alias 'violent' -> {CRIME_DEFAULT}): "
        ).strip()

        try:
            crime_var = resolve_crime_var(crime_input)
        except ValueError as e:
            print(e)
            continue
        
        if crime_var not in df_sel.columns:
            print(f"Variabile {crime_var} non trovata nel dataset.")
            continue
        
        plt.plot(df_sel[YEAR_COL], df_sel[crime_var])
        plt.xlabel("Anno")
        plt.ylabel(crime_var)
        plt.title(f"{crime_var} medio negli USA ({anno_min}-{anno_max})")
        plt.grid(True)
        plt.tight_layout()
        plt.show()
    
    # ====== OPZIONE 2: ABORTION RATE ======
    elif scelta == "2":
        if ABORT_RATE_COL not in df_sel.columns:
            print(f"La colonna {ABORT_RATE_COL} non esiste nel dataset.")
            continue
        
        plt.plot(df_sel[YEAR_COL], df_sel[ABORT_RATE_COL])
        plt.xlabel("Anno")
        plt.ylabel("Abortion rate (residenti)")
        plt.title(f"Abortion rate (residenti) negli USA ({anno_min}-{anno_max})")
        plt.grid(True)
        plt.tight_layout()
        plt.show()
    
    # ====== OPZIONE 3: GRAFICO DINAMICO A DOPPIO ASSE ======
    elif scelta == "3":
        print("\nVariabili di crime disponibili (alias -> nome colonna):")
        for full in crime_rate_cols:
            alias = ALIAS_CRIME.get(full, "")
            if alias:
                print(f" - {alias:10s} ({full})")
            else:
                print(f" - {full}")
        
        crime_input = input(
            f"\nScegli la variabile di crime per il grafico "
            f"(alias o nome completo, default: alias 'violent'): "
        ).strip()

        try:
            crime_var = resolve_crime_var(crime_input)
        except ValueError as e:
            print(e)
            continue
        
        if crime_var not in df_sel.columns:
            print(f"Variabile {crime_var} non trovata nel dataset.")
            continue
        
        # tengo solo gli anni dove ho sia crime sia abortion_rate_lag18
        df_plot = df_sel.dropna(subset=["abortion_rate_lag18", crime_var])
        
        if df_plot.empty:
            print("Nessun dato valido (tutti NaN dopo il lag). "
                  "Prova con un intervallo di anni più ampio, es. dal 1995 in poi.")
            continue
        
        fig, ax1 = plt.subplots()
        
        # linea 1: crime rate (asse sinistro)
        ax1.plot(df_plot[YEAR_COL], df_plot[crime_var], linewidth=2)
        ax1.set_xlabel("Anno")
        ax1.set_ylabel(crime_var)
        ax1.grid(True)
        
        # linea 2: abortion_rate_lag18 (asse destro)
        ax2 = ax1.twinx()
        ax2.plot(df_plot[YEAR_COL], df_plot["abortion_rate_lag18"], linewidth=2)
        ax2.set_ylabel("Abortion rate (lag 18 anni)")
        
        plt.title(f"{crime_var} e abortion_rate_lag18 negli USA ({anno_min}-{anno_max})")
        plt.tight_layout()
        plt.show()
    
    else:
        print("Scelta non valida.")

    input("\nNUOVA RICHIESTA - premi Invio per continuare... ")
