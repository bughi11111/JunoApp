# Juno Wine Garden — Mobile App & Kitchen Display

Aplicație mobilă (Python / Kivy) restructurată pe arhitectură modernă **MVVM + Repository/Service Layer**, conectată prin REST API la backend-ul Flask și ecranul Kitchen Display System (KDS).

## Structura proiectului

```text
├── main.py                     # Entry point aplicație mobilă (Kivy)
├── run_backend.py              # Entry point server REST API & KDS (Flask)
├── requirements.txt            # Dependențe Python
├── app/
│   ├── app.py                  # Container DI, ScreenManager, polling notificări
│   ├── core/                   # Config, SQLite DatabaseManager, securitate PBKDF2
│   ├── models/                 # Modele de domeniu (User, MenuItem, CartItem, Reservation, Order)
│   ├── repositories/           # Acces date (SQLite, menu.json, HTTP REST API)
│   ├── services/               # Logică de business (Auth, Cart, Reservation, Order)
│   ├── viewmodels/             # State & logică de prezentare decuplată de Kivy
│   ├── ui/
│   │   ├── theme.py            # Paletă culori & design tokens Juno
│   │   ├── widgets/            # Componente reutilizabile (BackButton, ProductCard, CartItemRow, TableButton)
│   │   ├── screens/            # Ecrane Kivy (Login, Home, Menu, Reservation, Cart)
│   │   └── kv/                 # Layout-uri KV modulare per temă/ecran
│   └── assets/                 # Imagini & catalog menu.json
├── backend/
│   ├── server.py               # Flask REST API (/api/orders, /ready, /ack)
│   ├── storage.py              # Stocare thread-safe pentru comenzi
│   └── templates/
│       └── kitchen_display.html# Interfață Kitchen Display cu auto-refresh
└── tests/                      # Teste unitare & integrare
```

## Rulare

Folosind mediul virtual `.venv` din rădăcina proiectului:

1. **Pornește serverul Kitchen Display & API** (opțional pentru funcționare offline, necesar pentru KDS & notificări):
   ```powershell
   .\.venv\Scripts\python.exe run_backend.py
   ```
   Kitchen Display este disponibil la `http://127.0.0.1:5000/`.

2. **Pornește aplicația mobilă**:
   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```
   Cont implicit de test: `admin` / `1234`.

3. **Rulează testele**:
   ```powershell
   .\.venv\Scripts\python.exe -m unittest discover -s tests -v
   ```
