# Masca Sender

Outil web simple pour envoyer des emails en masse :

- en **SMTP classique** (serveur mail)
- via **API d'emailing** (SendGrid, Mailgun)
- via **Custom API** (votre propre endpoint HTTP)

## Structure du projet

- `main.py` : code Python (Flask) du serveur web
- `templates/index.html` : interface web (formulaire d'envoi)
- `requirements.txt` : dépendances Python

## Utilisation en local (sur ton PC)

1. Installe Python 3 si ce n’est pas déjà fait.
2. Dans un terminal, place-toi dans le dossier `Sender`.
3. Installe les dépendances :

   ```bash
   pip install -r requirements.txt
   ```

4. Lance l'application :

   ```bash
   python main.py
   ```

5. Ouvre un navigateur et va sur `http://localhost:8080`.

## Utilisation sur Replit

1. Crée un nouveau Repl **Python**.
2. En haut à gauche, importe ces 3 fichiers :
   - `main.py`
   - `requirements.txt`
   - le dossier `templates` avec `index.html` dedans.
3. Dans l’onglet **Shell**, exécute :

   ```bash
   pip install -r requirements.txt
   ```

4. Clique sur **Run** pour lancer `main.py`.
5. Utilise l’URL générée par Replit pour accéder à l’interface.

