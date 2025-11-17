FROM python:3.11

#  repertoire de travail dans le conteneur
WORKDIR /app

#  copie les dependances du fichier requirement
COPY  requirements.txt .

# installe des bibliotheques
RUN pip install --no-cache-dir -r requirements.txt

# copie le dossier backend 
COPY . .

#  s'execute lorsque le conteneur demarre
CMD ["flask", "run", "--host=0.0.0.0", "--port=27107", "--port=5000"]