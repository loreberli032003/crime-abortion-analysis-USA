\# Crime & Abortion Analysis (USA)  
Analisi empirica del legame tra tassi di criminalità e tassi di aborto negli Stati Uniti, con un focus sul ritardo generazionale di 18 anni (Donohue & Levitt, 2001).    
Il progetto utilizza dati annuali aggregati per anno e include grafici dinamici generati tramite Python.

\---

\#\# 📁 Contenuto del repository

\*\*1. \`analisi\_crime\_abortion.py\`\*\*    
Script Python principale.    
Include:  
\- lettura dei dataset  
\- pulizia e standardizzazione delle colonne  
\- merging dei dati crimine-aborto per anno  
\- aggregazione annuale per media sui 50 stati  
\- costruzione dell’abortion rate "lag 18"  
\- menu interattivo a console per generare grafici:  
  \- andamento del crime rate  
  \- andamento dell’abortion rate  
  \- grafico dinamico con doppio asse (crime vs aborto lag 18\)

\*\*2. \`dati\_crimini\_USA.csv\`\*\*    
Dataset che contiene i tassi di criminalità violenta e contro la proprietà negli Stati Uniti (per stato, per anno).

\*\*3. \`dati\_aborti\_USA.csv\`\*\*    
Dataset che contiene i tassi di aborto (residenti) per anno negli Stati Uniti.

\---

\#\# ▶️ Come eseguire il progetto

\#\#\# 1\. Installazione dipendenze  
Assicurati di avere Python 3.10+ installato.    
Installa le librerie necessarie:

\`\`\`bash  
pip install pandas numpy matplotlib

### **2\. Esecuzione dello script**

Dal terminale, nella cartella del progetto:

`python analisi_crime_abortion.py`

Comparirà un menu interattivo:

`=== Analisi crime & abortion (USA) ===`  
`0) Esci`  
`1) Grafico del crime rate medio nel tempo`  
`2) Grafico dell'abortion rate nel tempo`  
`3) Grafico: crime rate e abortion rate lag 18`

Lo script chiederà:

* l’intervallo di anni da analizzare

* la variabile di crime (tramite alias o nome completo)

## **Output generati**

### **🔹 Grafico del crime rate nel tempo**

Mostra l’evoluzione del crime rate medio negli USA.

### **🔹 Grafico dell’abortion rate nel tempo**

Mostra la variazione storica dei tassi di aborto.

### **🔹 Grafico doppio asse: crime vs abortion (lag 18\)**

Confronta:

* crime rate

* tasso di aborto della coorte nata 18 anni prima  
   Utile per interpretazioni sociologiche ed economiche.

## 

## 

## **Logica dell’analisi**

1. Lettura dei due dataset originali.

2. Pulizia dei nomi colonna e trasformazione dei valori.

3. Merge per anno tra criminalità e aborto.

4. Aggregazione annuale.

Creazione della variabile:

 `df_year["abortion_rate_lag18"] = df_year["abortion_rate_residents"].shift(18)`

5.   
6. Visualizzazioni grafiche tramite un menu dinamico.

