from pymongo import MongoClient
from bson import ObjectId
from gridfs import GridFS
from datetime import datetime, timezone
from flask import jsonify, request
import os
from db.languages_collection import languages_collection

# Connexion à MongoDB
client = MongoClient("mongodb://mongodb:27017/")

db = client["Nihil-database"]
fs = GridFS(db)  # Pour le stockage des fichiers audio

# Collections
users_collection = db["users"]
sentences_collection = db["sentences"]
languages_collection = db["languages"]
audio_collection = db["audios"]  # Pour les métadonnées

# def check_user_exists(user_id):
#     # Vérifie si l'utilisateur existe
#     try:
#         return users_collection.find_one({"_id": ObjectId(user_id)}) is not None
#     except:
#         return False

# def check_sentence_exists(sentence_id):
#     # Vérifie si la phrase exis
#     try:
#         return sentences_collection.find_one({"_id": ObjectId(sentence_id)}) is not None
#     except:
#         return False

# def check_language_exists(language_id):
#     # Vérifie si la langue exis
#     try:
#         return languages_collection.find_one({"_id": ObjectId(language_id)}) is not None
#     except:
#         return False
# #  read audio 
# def get_sentence_text(sentence_id):
#     # """Récupère le texte d'une phrase"""
#     try:
#         sentence = sentences_collection.find_one({"_id": ObjectId(sentence_id)})
#         return sentence.get("sentence_source", "") if sentence else ""
#     except:
#         return ""
    
# def  get_language_name(language_id):
#     try:
#         get_language_name = languages_collection.find_one({"id":ObjectId(language_id) })
#         return get_language_name.get("nom de la langue", "") if get_language_name else ""
#     except:
#         return ""


def check_sentence_exists(sentence_id):
    #Vérifie si la phrase existe dans la collection sentences
    return sentences_collection.find_one({"_id": ObjectId(sentence_id)}) is not None

def check_user_exists(user_id):
   # Vérifie si l'utilisateur existe dans la collection users
    return users_collection.find_one({"_id": ObjectId(user_id)}) is not None

def check_language_exists(language_id):
    #Vérifie si la langue existe dans la collection languages
    return languages_collection.find_one({"_id": ObjectId(language_id)}) is not None   

def  get_language_name(language_id):
    try:
        # Recherche la langue par son ID
        language = languages_collection.find_one({"_id": ObjectId(language_id)})
        
        # Retourne le nom si trouvé, sinon une chaîne vide
        return language.get("name", "") if language else ""
        
    except Exception as e:
        print(f"Erreur lors de la récupération de la langue: {str(e)}")
        return ""
     
def get_sentence_text(sentence_id):
    # """Récupère le texte d'une phrase"""
    try:
        sentence = sentences_collection.find_one({"_id": ObjectId(sentence_id)})
        return sentence.get("sentence_source", "") if sentence else ""
    except:
        return ""
    
    
    
    
#     recuperation audio
def get_audio_with_sentence(audio_id, include_file=True):
    
    # Récupère un audio par son ID avec la phrase associée
    # audio_id: ID de l'audio (GridFS ID ou metadata ID)
    # include_file: Si True, retourne le fichier audio, sinon seulement les métadonnées
    # 
    try:
        # Trouver les métadonnées de l'audio
        metadata = audio_collection.find_one({"_id": ObjectId(audio_id)})
        
        if not metadata:
            # Si pas trouvé dans metadata, chercher directement dans GridFS
            try:
                audio_file = fs.get(ObjectId(audio_id))
                # Créer des métadonnées minimales
                metadata = {
                    "gridfs_id": ObjectId(audio_id),
                    "filename": audio_file.filename,
                    "upload_date": audio_file.upload_date,
                    "user_id": audio_file.user_id if hasattr(audio_file, 'user_id') else None,
                    "sentence_id": audio_file.sentence_id if hasattr(audio_file, 'sentence_id') else None,
                    "language_id": audio_file.language_id if hasattr(audio_file, 'language_id') else None
                }
            except:
                return {
                    "success": False,
                    "error": "Audio non trouvé"
                }
        
        # Récupérer la phrase associée
        sentence_data = None
        if metadata.get("sentence_id"):
            sentence = sentences_collection.find_one({"_id": metadata["sentence_id"]})
            if sentence:
                sentence_data = {
                    "_id": str(sentence["_id"]),
                    "sentence_source": sentence.get("sentence_source", ""),
                    "created_at": sentence.get("created_at", ""),
                    "language": sentence.get("language", "")
                }
        
        # Récupérer les informations utilisateur
        user_data = None
        if metadata.get("user_id"):
            user = users_collection.find_one({"_id": metadata["user_id"]})
            if user:
                user_data = {
                    "_id": str(user["_id"]),
                    "username": user.get("username", ""),
                    "email": user.get("email", "")
                }
        
        # Récupérer les informations langue
        language_data = None
        if metadata.get("language_id"):
            language = languages_collection.find_one({"_id": metadata["language_id"]})
            if language:
                language_data = {
                    "_id": str(language["_id"]),
                    "name": language.get("name", ""),
                    "code": language.get("code", "")
                }
        
        # Construire la réponse
        result = {
            "success": True,
            "audio": {
                "_id": str(metadata.get("_id", "")),
                "gridfs_id": str(metadata.get("gridfs_id", "")),
                "original_filename": metadata.get("original_filename", ""),
                "file_extension": metadata.get("file_extension", ""),
                "file_size": metadata.get("file_size", 0),
                "upload_date": metadata.get("upload_date", ""),
                "transcription": metadata.get("transcription", ""),
                "duration": metadata.get("duration", 0)  # en secondes
            },
            "sentence": sentence_data,
            "user": user_data,
            "language": language_data
        }
        
        # Inclure le fichier audio si demandé
        if include_file:
            gridfs_id = metadata.get("gridfs_id")
            if gridfs_id:
                try:
                    audio_file = fs.get(gridfs_id)
                    result["audio"]["content"] = audio_file.read()
                    result["audio"]["content_type"] = audio_file.content_type
                except Exception as e:
                    result["audio"]["content_error"] = f"Impossible de récupérer le fichier: {str(e)}"
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Erreur lors de la récupération: {str(e)}"
        }                 
        
     
     
        
        #  create audio
def create_audio(audio_data):
    
    # Crée un ou plusieurs enregistrements audio
    # audio_data: dict ou list de dict avec:
    # - user_id: ID de l'utilisateur
    # - sentence_id: ID de la phrase
    # - language_id: ID de la langue cible
    # - audio_file: fichier audio (FileStorage)
    
    
    # Normaliser les données (support single ou multiple)
    audio_list = audio_data if isinstance(audio_data, list) else [audio_data]
    results = []
    errors = []
    
    for idx, audio_item in enumerate(audio_list):
        try:
            # Vérifications obligatoires
            required_fields = ['user_id', 'sentence_id', 'language_id', 'audio_file']
            for field in required_fields:
                if field not in audio_item:
                    errors.append(f"Audio {idx}: Champ manquant '{field}'")
                    continue
            
            user_id = audio_item['user_id']
            sentence_id = audio_item['sentence_id']
            language_id = audio_item['language_id']
            audio_file = audio_item['audio_file']
            
            # Vérifier l'existence des références
            # if not check_user_exists(user_id):
            #     errors.append(f"Audio {idx}: Utilisateur avec ID {user_id} non trouvé")
            #     continue
                
            if not check_sentence_exists(sentence_id):
                errors.append(f"Audio {idx}: Phrase avec ID {sentence_id} non trouvé")
                continue
                
            if not check_language_exists(language_id):
                errors.append(f"Audio {idx}: Langue avec ID {language_id} non trouvé")
                continue
            
            # Récupérer le texte de la phrase et le nom de la langue
            sentence_text = get_sentence_text(sentence_id)
            if not sentence_text:
                errors.append(f"Audio {idx}: Impossible de récupérer le texte de la phrase")
                continue
            
            # Récupérer le nom de la langue
            language_name = get_language_name(language_id)
            if not language_name:
                errors.append(f"Audio {idx}: Impossible de récupérer le nom de la langue")
                continue
            
            # Vérifier le type de fichier
            allowed_extensions = ['.mp3', '.wav', '.waptt', '.ogg', '.m4a']
            filename = audio_file.filename
            file_ext = os.path.splitext(filename)[1].lower()
            
            if file_ext not in allowed_extensions:
                errors.append(f"Audio {idx}: Format de fichier non supporté: {file_ext}")
                continue
            
            # Lire le fichier audio
            audio_content = audio_file.read()
            
            # Sauvegarder dans GridFS (sans transcription et upload_date)
            audio_id = fs.put(
                audio_content,
                filename=filename,
                user_id=ObjectId(user_id),
                sentence_id=ObjectId(sentence_id),
                language_id=ObjectId(language_id),
                content_type=audio_file.content_type
            )
            
            # Créer les métadonnées dans la collection audio avec la structure souhaitée
            audio_metadata = {
                "gridfs_id": audio_id,
                "Audio-traduction": {
                    "user_id": ObjectId(user_id),
                    "sentence_id": ObjectId(sentence_id),
                    "sentence_text": sentence_text,  # Le texte original de la phrase
                    "language_id": ObjectId(language_id),
                    "language_name": language_name,  # Nom de la langue
                    "original_filename": filename,
                    "file_extension": file_ext,
                    "file_size": len(audio_content)
                }
            }
            
            # Insérer les métadonnées
            result = audio_collection.insert_one(audio_metadata)
            
            results.append({
                "success": True,
                "audio_id": str(audio_id),
                "metadata_id": str(result.inserted_id),
                "filename": filename
            })
            
        except Exception as e:
            errors.append(f"Audio {idx}: Erreur lors de l'insertion - {str(e)}")
    
    return {
        "success": len(errors) == 0,
        "inserted_count": len(results),
        "results": results,
        "errors": errors
    }    
   
   
    
    #  delete audio
def delete_audio(audio_id):
    
    # Supprime un audio et ses métadonnées
    # audio_id: ID de l'audio (GridFS ID ou metadata ID)
    
    try:
        # Trouver les métadonnées
        metadata = audio_collection.find_one({"_id": ObjectId(audio_id)})
        
        if metadata:
            # Supprimer le fichier GridFS
            gridfs_id = metadata.get("gridfs_id")
            if gridfs_id:
                fs.delete(gridfs_id)
            
            # Supprimer les métadonnées
            audio_collection.delete_one({"_id": ObjectId(audio_id)})
            
            return {
                "success": True,
                "message": "Audio et métadonnées supprimés avec succès",
                "deleted_id": audio_id
            }
        else:
            # Essayer de supprimer directement de GridFS
            try:
                fs.delete(ObjectId(audio_id))
                return {
                    "success": True,
                    "message": "Audio supprimé de GridFS",
                    "deleted_id": audio_id
                }
            except:
                return {
                    "success": False,
                    "error": "Audio non trouvé"
                }
                
    except Exception as e:
        return {
            "success": False,
            "error": f"Erreur lors de la suppression: {str(e)}"
        } 