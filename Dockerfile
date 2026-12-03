FROM ghcr.io/efrei-m2-kraken-bill-carel-hatim/kraken-python
# Tout le reste vient des instructions ONBUILD de l'image de base Kraken
# (images/python/Dockerfile.base) : dépendances, code, nettoyage, utilisateur non-root,
# CMD ["python", "-m", "app.main"]. Le job écrit dans /app/output (OUTPUT_DIR par défaut).
