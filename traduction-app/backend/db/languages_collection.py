# database.py
from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId

# Configuration de la connexion MongoDB
client = MongoClient("mongodb://mongodb:27017/")
db = client["Nihil-database"]
languages_collection = db["languages"]



# ----------------------- ADD LANGUAGES ----------------------------
from datetime import datetime
from db.languages_collection import languages_collection

def add_language(name, small_history=None):
    # Validation des paramètres
    if not name or not isinstance(name, str) or not name.strip():
        raise ValueError("Le nom de la langue est obligatoire et doit être une chaîne non vide")
    
    if small_history is not None:
        # Vérifier que small_history est une liste
        if not isinstance(small_history, list):
            raise TypeError("Le paramètre 'small_history' doit être une liste")
        
        # Vérifier que chaque élément de la liste est un dictionnaire
        for i, item in enumerate(small_history):
            if not isinstance(item, dict):
                raise TypeError(f"L'élément {i} de small_history doit être un dictionnaire")
            
            # Optionnel: valider la structure des dictionnaires
            if not item:  # dictionnaire vide
                raise ValueError(f"Le dictionnaire à l'index {i} ne peut pas être vide")
    
    # Nettoyer les données
    name = name.strip()
    
    if small_history is not None:
        # Nettoyer chaque dictionnaire dans la liste
        cleaned_history = []
        for item in small_history:
            if item:  # seulement si le dictionnaire n'est pas vide
                cleaned_item = {}
                for key, value in item.items():
                    # Convertir les valeurs en string et nettoyer
                    if value is not None:
                        cleaned_value = str(value).strip()
                        if cleaned_value:  # seulement si la valeur n'est pas vide après nettoyage
                            cleaned_item[str(key).strip()] = cleaned_value
                
                # Ajouter seulement si le dictionnaire nettoyé n'est pas vide
                if cleaned_item:
                    cleaned_history.append(cleaned_item)
        
        # Si la liste devient vide après nettoyage, on la met à None
        small_history = cleaned_history if cleaned_history else None
    
    # Préparer le document à insérer
    language_doc = {
        "name": name
    }
    
    # Ajouter small_history seulement si fourni et non vide
    if small_history is not None:
        language_doc["small_history"] = small_history
    
    # Insérer dans la base de données
    result = languages_collection.insert_one(language_doc)
    
    # Récupérer le document créé
    created_language = languages_collection.find_one({"_id": result.inserted_id})
    
    # Convertir en format de réponse
    response = {
        "id": str(created_language["_id"]),
        "name": created_language["name"],
    }
    
    # Ajouter small_history seulement s'il existe
    if "small_history" in created_language:
        response["small_history"] = created_language["small_history"]
    
    return response



# ---------------------- SUPPRIMER LES LANGUES------------------------------ ----
from bson import ObjectId
from db.languages_collection import languages_collection

def delete_language_by_id(language_id):
    
    # Fonction pour supprimer une langue spécifiquement par son ID MongoDB
    
    
    # Validation de l'ID
    if not language_id or not isinstance(language_id, str):
        raise ValueError("L'ID de la langue est obligatoire et doit être une chaîne")
    
    language_id = language_id.strip()
    if not language_id:
        raise ValueError("L'ID de la langue ne peut pas être vide")
    
    if not ObjectId.is_valid(language_id):
        raise ValueError("ID MongoDB invalide")
    
    # Supprimer la langue par ID
    result = languages_collection.delete_one({"_id": ObjectId(language_id)})
    
    # Retourner True si un document a été supprimé, False sinon
    return result.deleted_count > 0




# --------------------------RECHERCHER UNE LANGUE--------------------------------
from bson import ObjectId
from bson.errors import InvalidId

def search_language_by_name(language_name):
    # Utilisation directe de languages_collection importée
    
    # Validation du nom
    if not language_name or not isinstance(language_name, str):
        raise ValueError("Le nom de la langue est obligatoire et doit être une chaîne")
    
    language_name = language_name.strip()
    if not language_name:
        raise ValueError("Le nom de la langue ne peut pas être vide")
    
    # Recherche insensible à la casse
    language = languages_collection.find_one({
        "name": {"$regex": f"^{language_name}$", "$options": "i"}
    })
    
    if language:
        # Convertir en format de réponse
        language_data = {
            "id": str(language["_id"]),
            "name": language["name"]
        }
        # Ajouter small_history seulement s'il existe
        if "small_history" in language:
            language_data["small_history"] = language["small_history"]
        
        return language_data
    
    return None

# -------------------------- METTRE À JOUR UNE LANGUE --------------------------
from bson import ObjectId
from bson.errors import InvalidId

def update_language_by_id(language_id, updated_data):
    
    # Met à jour une langue en utilisant l'ObjectId MongoDB

    # Validation des données
    if not language_id or not isinstance(language_id, str):
        raise ValueError("L'ID de la langue est obligatoire et doit être une chaîne")
    
    if not updated_data or not isinstance(updated_data, dict):
        raise ValueError("Les données de mise à jour sont obligatoires")
    
    # Nettoyer l'ID
    language_id = language_id.strip()
    
    # Validation de la longueur (ObjectId fait 24 caractères)
    if len(language_id) != 24:
        raise ValueError("L'ID doit contenir 24 caractères hexadécimaux")
    
    try:
        # Convertir en ObjectId MongoDB
        object_id = ObjectId(language_id)
        
        # Mise à jour dans MongoDB
        result = languages_collection.update_one(
            {"_id": object_id},
            {"$set": updated_data}
        )
        
        return result.modified_count
        
    except InvalidId:
        raise ValueError("ID de langue invalide - doit être un ObjectId MongoDB valide")
    except Exception as e:
        raise ValueError(f"Erreur lors de la mise à jour: {str(e)}")








































# from pymongo import MongoClient
# from bson.objectid import ObjectId
# from db.sentences_collection import validate_user_exists
# from typing import Union, List, Dict
# from datetime import datetime, timezone
# import os
# from werkzeug.utils import secure_filename

# # Connexion MongoDB


# AJOUTER une langue
# def allowed_file(filename):
#     ALLOWED_EXTENSIONS = {'mp3', 'wav', 'waptt', 'mp4'}
#     return '.' in filename and \
#            filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
           
# def add_language(language_data: Dict, contributor_id: str, audio_files: List = None, audio_texts: List[str] = None) -> Dict:
#     #fichier audio, content-type: multipart/form-data
        
#     # Validation de l'utilisateur
#     if not validate_user_exists(contributor_id):
#         return {
#             "success": False,
#             "errors": ["Utilisateur non trouvé"]
#         }

#     # Champs obligatoires
#     required_fields = {
#         "name": str,
#         "region": str
        
#     }

#     # Validation des données oligatoires
#     errors = []
#     for field, field_type in required_fields.items():
#         if field not in language_data:
#             errors.append(f"Champ manquant: {field}")
#         elif not isinstance(language_data[field], field_type):
#             errors.append(f"Type invalide pour: {field}")

#     # Validation optionnelle des phrases (Seulement si present)
#     if "sample_phrases" in language_data:
#         if not isinstance(language_data["sample_phrases"], list):
#             errors.append("sample_phrases doit etre une liste")
#         else:
#             for i, phrase in enumerate(language_data["sample_phrases"]):
#                 phrase_errors = []
#                 if "language" not in phrase:
#                     phrase_errors.append("language")
#                 if "text" not in phrase:
#                     phrase_errors.append("text")
#                 if "french_translation" not in phrase:
#                     phrase_errors.append("french_translation")
                
#                 if phrase_errors:
#                     errors.append(f"Phrase {i}: Champs manquants: {', '.join(phrase_errors)}")
#     else:
#         # si sample_phrases n'est pas fourni, on initialise une liste vide
#         language_data["sample_phrases"] = []
#     if errors:
#         return {
#             "success": False,
#             "errors": errors
#         }

#     try:
#         # Gestion des fichiers audio
#         processed_audios = []
#         if audio_files:
#             for i, audio_file in enumerate(audio_files):
#                 if audio_file and allowed_file(audio_file.filename):
#                     # Création du dossier
#                     lang_folder = f"audio/{language_data['name'].lower()}"
#                     os.makedirs(lang_folder, exist_ok=True)
                    
#                     # Sauvegarde
#                     filename = secure_filename(f"audio_{datetime.now().timestamp()}_{i}.mp3")
#                     audio_path = os.path.join(lang_folder, filename)
#                     audio_file.save(audio_path)
#                     # recuperatio dynamique du texte francais 
#                     exte_francais = 'Texte non fourni'
#                     if audio_texts and i < len(audio_texts):
#                         texte_francais = audio_texts[i]
                        
#                     processed_audios.append({
#                         "texte_francais": "Texte_francais",  # À récupérer du frontend
#                         "langue": language_data["name"],
#                         "audio_url": audio_path,
#                         "original_filename": audio_file.filename
#                     })

#         # Document à insérer
#         language_doc = {
#             "name": language_data["name"],
#             "region": language_data["region"],
#             "contributor_id": ObjectId(contributor_id),
#             "sample_phrases": language_data["sample_phrases"],
#             "sample_audios": processed_audios,
#             "created_at": datetime.now(timezone.utc),
            
#         }
#         # Champs optionnels
#         if "history" in language_data:
#             language_doc["history"] = language_data["history"]

#         # Insertion
#         result = languages_collection.insert_one(language_doc)

#         return {
#             "success": True,
#             "language_id": str(result.inserted_id),
#             "message": "Langue ajoutée avec succès"
#         }
#     except Exception as e:
#         # Nettoyage des fichiers en cas d'erreur
#         for audio in processed_audios:
#             if os.path.exists(audio["audio_url"]):
#                 os.remove(audio["audio_url"])
        
#         return {
#             "success": False,
#             "errors": [f"Erreur: {str(e)}"]
#         }
        
        
        
        
        
        
  
  
  
  
  
        
        
        
        
        
        
        
        




