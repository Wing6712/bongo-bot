# Bongo 🤖

Bongo est un bot Discord francophone propulsé par Gemini. Il répond aux messages privés, aux mentions et aux réponses à ses messages. Sa personnalité est chaleureuse, naturelle et attentive, sans prétendre être une vraie personne.

## 1. Créer les clés nécessaires

- **Discord** : crée une application dans le [Discord Developer Portal](https://discord.com/developers/applications), ajoute un bot dans l'onglet **Bot**, puis génère un nouveau token. Comme le token partagé précédemment a été exposé, révoque-le avec **Reset Token** et ne le réutilise pas.
- Dans l'onglet **Bot**, active **Message Content Intent**.
- Dans **OAuth2 → URL Generator**, sélectionne `bot`, puis les permissions `View Channels`, `Send Messages`, `Read Message History` et `Send Messages in Threads` si tu veux l'utiliser dans les fils. Ouvre l'URL générée pour inviter le bot sur ton serveur.
- **Gemini** : crée une clé API depuis [Google AI Studio](https://aistudio.google.com/apikey).

## 2. Lancer Bongo sur ton ordinateur

Python 3.10+ est recommandé.

```bash
python -m venv .venv
```

Active ensuite l'environnement virtuel :

- Windows PowerShell : `.venv\\Scripts\\Activate.ps1`
- macOS/Linux : `source .venv/bin/activate`

Installe les dépendances :

```bash
pip install -r requirements.txt
```

Définis `DISCORD_TOKEN` et `GEMINI_API_KEY` dans l'environnement avant de démarrer. Ne colle pas les clés dans `main.py` et ne les commite jamais dans Git.

macOS/Linux :

```bash
export DISCORD_TOKEN="ton_nouveau_token_discord"
export GEMINI_API_KEY="ta_cle_gemini"
python main.py
```

Windows PowerShell :

```powershell
$env:DISCORD_TOKEN="ton_nouveau_token_discord"
$env:GEMINI_API_KEY="ta_cle_gemini"
python main.py
```

Quand le terminal affiche que Bongo est connecté, teste-le en MP ou mentionne-le sur ton serveur.

## 3. Le laisser en ligne

Le bot doit tourner dans un processus Python qui reste actif. Le dépôt GitHub contient le code, mais GitHub ne l'exécute pas. Pour le garder en ligne, déploie-le chez un hébergeur qui prend en charge les **background workers** ou les **processus persistants**. Ajoute `DISCORD_TOKEN` et `GEMINI_API_KEY` dans les variables/secrets de l'hébergeur, puis utilise cette commande de démarrage :

```bash
python main.py
```

Ne publie jamais ces valeurs dans le dépôt, un ticket ou une capture d'écran. Le bot conserve son historique de conversation en mémoire : celui-ci est réinitialisé lorsqu'il redémarre.
