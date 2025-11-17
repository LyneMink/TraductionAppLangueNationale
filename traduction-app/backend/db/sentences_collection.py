from pymongo import MongoClient
from datetime import datetime, timezone
from bson import ObjectId
from flask import jsonify, request 
from typing import Union, List, Dict




# Connexion à MongoDB
client = MongoClient("mongodb://mongodb:27017/")

db = client["Nihil-database"]
sentences_collection = db["sentences"]
users_collection = db["users"]


# --------------- INSERTION DE PHRASES ---------------------
def validate_user_exists(user_id: str) -> bool:
    # Vérifie si un utilisateur existe dans users_collection
    try:
        return users_collection.count_documents({"_id": ObjectId(user_id)}) > 0
    except:
        return False

def insert_sentences(sentences_data: Union[Dict, List[Dict]]) -> Dict:
    

    # Normalisation des données
    sentences_list = []
    if isinstance(sentences_data, dict):
        sentences_list = [sentences_data]
    elif isinstance(sentences_data, list):
        sentences_list = sentences_data
    else:
        return {
            "success": False,
            "inserted_count": 0,
            "errors": ["Format de données invalide. Doit être un dict ou une liste de dict"]
        }
    # Validation et formatage
    formatted_sentences = []
    errors = []
    
    for idx, sentence in enumerate(sentences_list):
        # Vérification des champs obligatoires
        required_fields = {
            "sentence_source": str
            
        }
        
        missing_fields = []
        invalid_types = []
        
        for field, field_type in required_fields.items():
            if field not in sentence:
                missing_fields.append(field)
            elif not isinstance(sentence[field], field_type):
                invalid_types.append(field)
        
        if missing_fields or invalid_types:
            error_msg = f"Phrase {idx}: "
            if missing_fields:
                error_msg += f"Champs manquants: {', '.join(missing_fields)}. "
            if invalid_types:
                error_msg += f"Types invalides pour: {', '.join(invalid_types)}"
            errors.append(error_msg)
            continue
        
        # Construction du document
        formatted_sentence = {
            "sentence_source": sentence["sentence_source"]
            }
        formatted_sentences.append(formatted_sentence)
    if errors:
        return {
            "success": False,
            "inserted_count": 0,
            "errors": errors
        }
    # Insertion MongoDB
    try:
        result = sentences_collection.insert_many(formatted_sentences)
        return {
            "success": True,
            "message": "sentences inserer",
            "inserted_count": len(result.inserted_ids),
            "errors": []
        }
    except Exception as e:
        return {
            "success": False,
            "message": "sentences non inserer ",
            "inserted_count": 0,
            "errors": [f"Erreur MongoDB: {str(e)}"]
        }



# ------------------- SUPPRESSION D'UNE PHRASE ----------------------------------
def delete_sentence(sentence_id: str) -> dict:
    try:
        
        if not (ObjectId.is_valid(sentence_id) ):
            return {
                "deleted_count": 0,
                "message": "Un ou plusieurs IDs ont un format invalide",
            }

        # Vérifie que le contributeur est bien auteur d'une traduction
        sentence = sentences_collection.find_one({
            "_id": ObjectId(sentence_id),
        })
        if not sentence:
            return {
                "deleted_count": 0,
                "message": "Phrase non trouvée",
            }
        # Suppression effective
        result = sentences_collection.delete_one({"_id": ObjectId(sentence_id)})
        return {
            "deleted_count": result.deleted_count,
            "message": "Phrase supprimée avec succès",
        }
    except Exception as e:
        return {
            "deleted_count": 0,
            "message": f"Erreur MongoDB: {str(e)}",
        }


# ------------------------- MISE À JOUR D'UNE PHRASES -----------------------
def update_sentence(sentence_id: str,  update_data: Dict, is_put: bool = False) -> Dict:
    try:
        # Validation de l'ownership
        sentence = sentences_collection.find_one({"_id": ObjectId(sentence_id)})
        if not sentence:
            return {
                "success": False,
                "error":  "Phrase non trouvée",
                "status_code": 404
            }
        
        # Définition des champs autorisés
        allowed_fields = {
            "sentence_source": str
            
        }
        # Validation différente selon PUT ou PATCH
        if is_put:
            # PUT: validation complète - tous les champs obligatoires
            missing_fields = []
            invalid_types = []
            
            for field, field_type in allowed_fields.items():
                if field not in update_data:
                    missing_fields.append(field)
                elif not isinstance(update_data[field], field_type):
                    invalid_types.append(field)
            
            if missing_fields or invalid_types:
                error_msg = ""
                if missing_fields:
                    error_msg += f"Champs manquants: {', '.join(missing_fields)}. "
                if invalid_types:
                    error_msg += f"Types invalides pour: {', '.join(invalid_types)}"
                
                return {
                    "success": False,
                    "error": error_msg,
                    "status_code": 400
                }
        else:
            # PATCH: validation partielle - seulement les champs fournis
            invalid_fields = []
            invalid_types = []
            
            for field, value in update_data.items():
                if field not in allowed_fields:
                    invalid_fields.append(field)
                elif not isinstance(value, allowed_fields[field]):
                    invalid_types.append(field)
            
            if invalid_fields or invalid_types:
                error_msg = ""
                if invalid_fields:
                    error_msg += f"Champs non autorisés: {', '.join(invalid_fields)}. "
                if invalid_types:
                    error_msg += f"Types invalides pour: {', '.join(invalid_types)}"
                
                return {
                    "success": False,
                    "error": error_msg,
                    "status_code": 400
                }
        # Préparation des données de mise à jour
        update_data_with_timestamp = {
            **update_data,
            "updated_at": datetime.now(timezone.utc)
        }
        # Mise à jour dans MongoDB
        result = sentences_collection.update_one(
            {"_id": ObjectId(sentence_id)},
            {"$set": update_data_with_timestamp}
        )
        if result.modified_count == 0:
            return {
                "success": False,
                "error": "Aucune modification effectuée",
                "status_code": 400
            }
        return {
            "success": True,
            "message": "Phrase mise à jour avec succès",
            "modified_count": result.modified_count,
            "status_code": 200
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Erreur lors de la mise à jour: {str(e)}",
            "status_code": 500
        }



# -----------------------RECHERCHE D'UNE SENTENCES SELON PLUSIEUR CRITERE -----------------------

def search_sentences(search_criteria: Dict) -> Dict:
    try:
        # Construction du filtre MongoDB
        filter_query = {}
        
        # Critère 1: ID de phrase spécifique
        if 'sentence_id' in search_criteria:
            try:
                filter_query['_id'] = ObjectId(search_criteria['sentence_id'])
            except:
                return {
                    "success": False,
                    "error": "ID de phrase invalide",
                    "status_code": 400
                }
    
        # Vérification qu'au moins un critère est fourni
        if not filter_query:
            return {
                "success": False,
                "error": "Aucun critère de recherche fourni",
                "status_code": 400
            }
        
        # Exécution de la recherche
        sentences = list(sentences_collection.find(filter_query))
        
        # Formatage des résultats
        formatted_sentences = []
        for sentence in sentences:
            formatted_sentences.append({
                'id': str(sentence['_id']),
                'sentence_source': sentence.get('sentence_source', '')
                
            })
        
        return {
            "success": True,
            "count": len(formatted_sentences),
            "data": formatted_sentences,
            "status_code": 200
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Erreur lors de la recherche: {str(e)}",
            "status_code": 500
        }


#---------------GET SENTENCES---------------------------------------























