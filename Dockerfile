FROM python:3.11-slim

# Empêcher Python d'écrire des fichiers .pyc et forcer l'affichage des logs en temps réel
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copier et installer les dépendances
COPY senegal_commerce/requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copier le reste du code
COPY senegal_commerce/ /app/

# Exposer le port de Django
EXPOSE 8000

# Lancer le serveur Django en production
CMD ["sh", "-c", "python manage.py collectstatic --noinput && python manage.py migrate && python manage.py create_africa_style && gunicorn senegal_commerce.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2"]
