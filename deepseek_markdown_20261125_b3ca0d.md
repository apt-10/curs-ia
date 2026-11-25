## Sessió 0.5 — La teva primera conversa amb una IA

**Què aprendràs:** Cridar un model de llenguatge des de Python. Aquesta és la sessió on veuràs la "màgia" per primera vegada.

> **Important:** En aquesta sessió farem servir tres eines diferents. Fixa't bé en la paraula que hi ha a sobre de cada pas:
> 🟢 **Al Navegador** (per crear el compte)
> 🔵 **Al PowerShell** (per donar ordres a l'ordinador)
> 🟠 **A VS Code** (per escriure i desar els fitxers)

### Pas 1. Obtenir la clau d'accés (API Key)
- 🟢 **On es fa:** Al Navegador web.
- **Com es fa:**
  1. Obre el navegador i ves a `platform.openai.com`. Crea un compte o inicia sessió.
  2. A la barra lateral esquerra, ves a **Billing** (Facturació). Fes clic a *Add payment method* (afegir mètode de pagament) i afegeix-hi 5 € de saldo (no et preocupis, 1.000 consultes costen menys d'1 €).
  3. Torna a la barra lateral i ves a **API keys**. Fes clic a *Create new secret key* (Crear clau secreta).
  4. Posa-li un nom (ex. "Curs IA") i fes clic a "Create".
  5. **Molt important:** Copia la clau que comença per `sk-...` i enganxa-la temporalment al Bloc de Notes. Aquesta clau només es mostra un cop. **No la comparteixis amb ningú.**

### Pas 2. Preparar l'entorn de treball
- 🔵 **On es fa:** Al PowerShell.
- **Com es fa:** Obre el PowerShell i assegura't que ets dins la carpeta `curs-ia` (si no, fes `cd $HOME\Desktop\curs-ia`). 
- Ara, escriu aquesta ordre per crear una "bombolla" (entorn virtual):
  ```powershell
  python -m venv .venv
  ```
- Activa aquesta bombolla (sabràs que està activa perquè veuràs `(.venv)` en blau al principi de la línia):
  ```powershell
  .venv\Scripts\activate
  ```
  *(Si et surt un error de seguretat d'Scripts, escriu això una sola vegada: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`, prem `S` i Enter).*
- Instal·la les llibreries necessàries:
  ```powershell
  pip install openai python-dotenv
  ```

### Pas 3. Desar la clau en un fitxer segur
- 🟠 **On es fa:** A VS Code.
- **Com es fa:**
  1. Obre VS Code. Si no tens la carpeta oberta, ves a *File → Open Folder* i tria `curs-ia`.
  2. Crea un fitxer nou (icona del full a l'esquerra) i anomena'l exactament: **`.env`** (amb el punt al davant, sense nom, sense res més).
  3. Dins del fitxer, escriu això (substituint la teva clau real):
     ```text
     OPENAI_API_KEY=sk-enganxa-aqui-la-teva-clau-real
     ```
  4. Guarda'l (`Ctrl + S`). 
  *(Aquest fitxer guarda la teva contrasenya de forma segura perquè el teu codi Python la pugui llegir sense que tu l'hagis d'escriure al codi cada vegada).*

### Pas 4. Escriure el codi de la IA
- 🟠 **On es fa:** A VS Code.
- **Com es fa:** Crea un altre fitxer nou i anomena'l **`hola_ia.py`**. Copia i enganxa aquest codi:
  ```python
  import os
  from dotenv import load_dotenv
  from openai import OpenAI

  # Això llegeix el fitxer .env i carrega la teva clau
  load_dotenv()
  client = OpenAI()

  print("Enviant la pregunta a la IA...")

  # Aquí enviem la pregunta a la IA
  resposta = client.chat.completions.create(
      model="gpt-4o-mini",
      messages=[
          {"role": "system", "content": "Ets un assistent concís."},
          {"role": "user",   "content": "Explica què és un token en 2 frases."},
      ],
      temperature=0.3,
  )

  # Aquí mostrem la resposta per pantalla
  print(resposta.choices[0].message.content)
  print("Tokens:", resposta.usage.total_tokens)
  ```
  5. Guarda'l (`Ctrl + S`).

### Pas 5. Executar el programa
- 🔵 **On es fa:** Al PowerShell.
- **Com es fa:** Torna al PowerShell (assegura't que encara veus `(.venv)` al principi de la línia). Escriu:
  ```powershell
  python hola_ia.py
  ```
- **Què hauria de passar:** Veuràs un missatge que diu *"Enviant la pregunta a la IA..."* i, un segon després, la IA et respondrà amb dues frases sobre què és un token. També et dirà quants tokens ha gastat.

### Pas 6. Experimentar (opcional però molt recomanat)
- 🟠 **On es fa:** A VS Code (per canviar el text) i al PowerShell (per tornar a executar).
- **Com es fa:** Canvia aquesta línia al teu `hola_ia.py`:
  `"content": "Explica què és un token en 2 frases."`
  Per aquesta altra:
  `"content": "Ets un pirata i respon en català antic. Explica què és un token."`
- Guarda el fitxer (`Ctrl + S`) i torna a executar `python hola_ia.py` al PowerShell. Mira com canvia la personalitat!

**Errors típics (I com solucionar-los):**

| Error que veus al PowerShell | Què vol dir | Solució |
|---|---|---|
| `ModuleNotFoundError: No module named 'openai'` | No has instal·lat la llibreria o no has activat el `.venv`. | Comprova que veus `(.venv)` i torna a fer `pip install openai python-dotenv`. |
| `AuthenticationError` o `401` | La clau no és correcta. | Obre el `.env` i comprova que no hi hagi espais en blanc ni cometes. Ha de ser `OPENAI_API_KEY=sk-...` |
| `insufficient_quota` | No tens saldo a OpenAI. | Ves a la pàgina de Billing d'OpenAI i afegeix-hi fons. |
| `python: can't open file 'hola_ia.py'` | El PowerShell no troba el teu fitxer. | Comprova que ets a la carpeta `curs-ia` al PowerShell (`dir`), i que el fitxer a VS Code es diu exactament `hola_ia.py` i no `hola_ia.py.txt`. |