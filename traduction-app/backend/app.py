from pymongo import MongoClient 
from flask import Flask, jsonify, request
from flask_cors import CORS
from bson import ObjectId
from db.users_collection import add_users
from db.users_collection import add_user
from db.users_collection import delete_user
from db.users_collection import users_collection   # pour la fonction update_user
from db.users_collection import search_user
from pymongo.errors import PyMongoError
from db.sentences_collection import sentences_collection   # pour la fonction update_user
from db.sentences_collection import insert_sentences  
from db.sentences_collection import delete_sentence
from db.sentences_collection import update_sentence
from db.sentences_collection import search_sentences
from db.languages_collection import languages_collection
from db.languages_collection import add_language 

from bson import ObjectId
        




app = Flask(__name__)
CORS(app)

# se connecter  au conteneur 
client = MongoClient("mongodb://mongodb:27017/")
#  cree ou accede a la base traduction_db
db = client["Nihil-database"]
users_collection = db["users"]
sentence_collection = db["sentences"]
language_collection = db["languages"]
translations_collection = db["translations"]




@app.route("/")
def home():
    return jsonify({"message": "API Nihil is running" })


#----------------------- ENDPOINTS FOR THE USERS COLLECTIONS------------------------------

# -----------ENDPOINT FOR READ USERS----------- 
@app.route("/users", methods=["GET"])
def get_all_users():
    users = list(db["users"].find({}))
    # Convertir ObjectId en string
    for user in users:
        user["_id"] = str(user["_id"])
    return jsonify(users)

# -----------ENDPOINT FOR CREATE USERS------------
@app.route("/users", methods=["POST"])
def insert_users():
    data = request.json
    
    result_ids = []
    # pour un seul user un dict  et plusieur user  une liste
    if isinstance(data, dict):
        ids = add_user(**data)
        result_ids.append(str(ids)) 
    elif isinstance(data, list):
        ids = add_users(data)
        result_ids = [str(user_id) for user_id in ids]
        
    return jsonify({"message": "Utilisateur(s) inséré(s) avec succès.", "user_id": result_ids})

# ------------ENDPOINT FOR DELETED THE USERS-----------------
@app.route("/users", methods=["DELETE"])
def delete_users():
    data_del = request.json
    if not data_del or "_id" not in data_del:
        return jsonify({"error": "L'_id de l'utilisateur est requis"})
    response = delete_user(data_del["_id"])
    return jsonify({"message": response})

#------------- ENDPOINT FOR UPDATE  ALL FIELDS OF USERS-------------
@app.route("/users/<string:user_id>", methods=["PUT"])
def update_users(user_id):
        new_data = request.json      #must have all fields
        required_fields = ["username", "email", "role", "language"]
        if not all (field in new_data for field in required_fields):
            return jsonify({"error": "tous les champs sont requis pour PUT"})
        obj_id = ObjectId(user_id)
        result = users_collection.replace_one(
            {"_id": obj_id}, new_data )
        if result.modified_count > 0:
            return jsonify({"message": "Utilisateur entirement remplace"})
        return jsonify({"error": "Utilisateur non trouve"})
    
# -------------ENDPOINT FOR UPDATE ONLY ONE FIELDS OF USERS-------------
@app.route("/users/<string:user_id>", methods=["PATCH"])
def update_user_partially(user_id):
    updates = request.json  # Contient uniquement les champs à modifier
    if not updates:
        return jsonify({"error": "Aucune donnée de mise à jour fournie"})
    response = users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": updates})
    if response.modified_count > 0:
        return jsonify({"message": "Champs utilisateur mis à jour"})
    return jsonify({"error": "Utilisateur non trouvé ou données identiques"})

# ---------ENDPOINT FOR FIND FIELDS OF USERS-------------
@app.route("/users/search", methods=["GET"])
def search_users():
    try:
        # Récupère les paramètres de recherche depuis l'URL
        search_args = request.args.to_dict()
        # Validation basique
        if not search_args:
            return jsonify({"error": "Aucun critère de recherche fourni"})
        # Appel de la fonction de recherche
        results = search_user(search_args)
        if not results:
            return jsonify({"message": "Aucun utilisateur trouvé"})
        return jsonify({"count": len(results), "results": results})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
    

   
# --------------------------SENTENCES COLLECTIONS --------------------------
 
# ------- ENDPOINTS FOR  GET SENTENCES COLLECTIONS ---------
# TODO : verifier et recuperer les phrases qui n'ont pas ete traduite par le user connecter
 
@app.route('/sentences', methods=['GET'])
def get_sentences():
    try:
         # Récupérer l'ID de l'utilisateur depuis les param
        user_id = request.args.get('user_id')
        
        if not user_id:
            return jsonify({
                'success': False,
                'error': 'ID utilisateur requis'
            }), 400
            
        try:
            user_object_id = ObjectId(user_id)
        except Exception  as e:
            return jsonify({
                'success': False,
                'error': f'ID utilisateur invalide: {str(e)}'
            }), 400
        
        print(f' Récupération des phrases pour user: {user_id}')
        
        
        translated_sentence_ids = translations_collection.distinct(
            "sentence_id", {"user_id": user_object_id}
        )
        #  recuperer les phrases non traduites par cet user
        untranslated_sentences = list(sentences_collection.find({
            "_id": {"$nin": translated_sentence_ids}
        }))     

        # Formatage des données
        formatted_sentences = []
        for sentence in untranslated_sentences:
            # Extraction des donnees pour la traductions
            formatted_sentences.append({
                'id': str(sentence ['_id']),
                'sentence_source': sentence.get('sentence_source', '')                                        
        })
           
        return jsonify({
            'success': True,
            'count': len(formatted_sentences),
            'data': formatted_sentences
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'message': f"Erreur lors de la récupération des phrases: {str(e)}",
            'count': 0,
            'data': []
        }), 500
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)     
        
#-------- ENDPOINT FOR CREATE / INSERT ONE OR MANY SENTENCES-------
@app.route('/sentences', methods=['POST'])
def handle_contributions():
    try:
        # Vérification plus robuste des données JSON
        if not request.is_json:
            return jsonify({
                "success": False,
                "message": "Content-Type must be application/json",
                "errors": ["Invalid content type"]
            }), 400
        
        data = request.get_json()
        
        # Vérification que data est bien un dictionnaire
        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "message": "Invalid JSON format",
                "errors": ["Expected a JSON object"]
            }), 400
        
        # Vérification des champs requis
        required_fields = ['sentences']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                "success": False,
                "message": "Missing required fields",
                "errors": [f"Missing: {', '.join(missing_fields)}"]
            }), 400
        
        # Vérification du type des champs
        if not isinstance(data['sentences'], (dict, list)):
            return jsonify({
                "success": False,
                "message": "Invalid sentences format",
                "errors": ["Sentences must be an object or array"]
            }), 400
        
        result = insert_sentences(
            sentences_data=data['sentences'],
        )
        
        if result.get("success", False):
            return jsonify({
                "success": True,
                "inserted_count": result['inserted_count'],
                "message": "Contributions saves with success"
            }), 201
        else:
            return jsonify({
                "success": False,
                "errors": result.get('errors', ["unknow error"]),
                "message": "Erreur de validation"
            }), 400
              
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "message": "Erreur serveur"
        }), 500


#--------DELETE SENTENCES-----------
@app.route('/sentences/<string:sentence_id>', methods=['DELETE'])
def delete_sentences(sentence_id):
        
    result = delete_sentence(sentence_id)

    if result.get("deleted_count", 0) > 0:
        return jsonify(result)
    else:
        return jsonify({
            "status": "error",
            "error": result.get("message", "Erreur inconnue")
        })



# ------------ENDPOINT FOR UPDATE SENTENCES----------------
@app.route('/sentences/<string:sentence_id>', methods=['PUT', 'PATCH'])
def handle_sentence_update(sentence_id):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "Données JSON requises"
            }), 400
        
        
        # Déterminer si c'est PUT ou PATCH
        is_put = request.method == 'PUT'
        
        # Préparer les données de mise à jour (exclure contributor_id)
        update_data = {k: v for k, v in data.items()}
        
        # Appeler la fonction de mise à jour
        result = update_sentence(
            sentence_id=sentence_id,
            update_data=update_data,
            is_put=is_put
        )
        
        # Réponse selon le résultat
        if result["success"]:
            return jsonify({
                "success": True,
                "message": result["message"],
                "modified_count": result["modified_count"],
                "sentence_id": sentence_id
            }), result["status_code"]
        else:
            return jsonify({
                "success": False,
                "error": result["error"],
                "sentence_id": sentence_id
            }), result["status_code"]
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Erreur serveur: {str(e)}",
            "sentence_id": sentence_id
        }), 500


# ------------ENDPOINT FOR SEARCH SENTENCES------------
@app.route('/sentences/search', methods=['GET'])
def search_sentences_route():
   # - /sentences/search?sentence_id=
    try:
        # Récupération des paramètres de query
        search_criteria = {} 
        # Récupérer tous les paramètres possibles
        if 'sentence_id' in request.args:
            search_criteria['sentence_id'] = request.args.get('sentence_id')

        # Exécuter la recherche
        result = search_sentences(search_criteria)
        
        if result["success"]:
            return jsonify({
                "success": True,
                "count": result["count"],
                "data": result["data"]
            }), result["status_code"]
        else:
            return jsonify({
                "success": False,
                "error": result["error"]
            }), result["status_code"]
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Erreur serveur: {str(e)}"
        }), 500
        
        
        


#--------------------------------- TRANSLATION  COLLECTION----------------------------
from flask import Flask, request, jsonify
from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId
from bson.json_util import dumps
import json
from db.translation_collection import create_translation, get_translation, get_translations_by_language , get_translations_by_user, get_translations_by_sentence
from db.translation_collection import add_translation_to_existing, update_translation_text, delete_translation, remove_translation_from_doc

# ------ Fonctions de vérification -----
def check_sentence_exists(sentence_id):
    return sentences_collection.find_one({"_id": ObjectId(sentence_id)}) is not None

def check_user_exists(user_id):
    return users_collection.find_one({"_id": ObjectId(user_id)}) is not None

def check_language_exists(language_id):
    return language_collection.find_one({"_id": ObjectId(language_id)}) is not None

# Helper function pour les réponses JSON
def json_response(data, status=200):
    return app.response_class(
        response=dumps(data),
        status=status,
        mimetype='application/json'
    )


# ------------------ CREATE ------------------------
from flask import Flask, request, jsonify
from bson import ObjectId
from datetime import datetime, timezone
from pymongo.errors import PyMongoError

@app.route('/translations', methods=['POST'])
def create_translation_route():
    """
    Route pour créer une nouvelle traduction
    Attend un JSON avec:
    {
        "target_language_id": "id_de_la_langue",
        "translations_data": {
            "sentence_id": "id_de_la_phrase",
            "translated_text": "texte_traduit",
            "user_id": "id_utilisateur",
            "rating": 5  # optionnel
        }
    }
    """
    try:
        print("traduction recu")
        print("Content-Type:", request.content_type)
        
        # Vérifier que la requête contient du JSON
        if not request.is_json:
            print(" Erreur: Content-Type doit être application/json")
            return jsonify({
                "success": False,
                "error": "Content-Type doit être application/json"
            }), 400
        
        # Lire les données JSON
        data = request.get_json()
        print(" Données JSON reçues:", data)
        
        # Validation des champs requis
        if not data:
            return jsonify({
                "success": False,
                "error": "Aucune donnée reçue"
            }), 400
        
        if 'target_language_id' not in data:
            return jsonify({
                "success": False,
                "error": "Champ requis: target_language_id"
            }), 400
            
        if 'translations_data' not in data:
            return jsonify({
                "success": False,
                "error": "Champ requis: translations_data"
            }), 400
        
        # Vérifier que translations_data est un dictionnaire
        translations_data = data['translations_data']
        if not isinstance(translations_data, dict):
            return jsonify({
                "success": False,
                "error": "translations_data doit être un objet JSON"
            }), 400
        
        # Validation des champs dans translations_data
        required_fields = ['sentence_id', 'translated_text', 'user_id']
        for field in required_fields:
            if field not in translations_data:
                return jsonify({
                    "success": False,
                    "error": f"Champ manquant dans translations_data: {field}"
                }), 400
        
        print(" Données validées, appel à create_translation...")
        
        # Appeler votre fonction create_translation
        translation_id = create_translation(
            data['target_language_id'], 
            translations_data
        )
        
        print(f" Traduction créée avec ID: {translation_id}")
        
        return jsonify({
            "success": True,
            "message": "Traduction créée avec succès",
            "translation_id": str(translation_id),
            "data": {
                "target_language_id": data['target_language_id'],
                "sentence_id": translations_data['sentence_id'],
                "user_id": translations_data['user_id']
            }
        }), 201
        
    except ValueError as e:
        print(f" ValueError: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400
        
    except PyMongoError as e:
        print(f" MongoDB Error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Erreur de base de données: {str(e)}"
        }), 500
        
    except Exception as e:
        print(f" Exception non gérée: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "success": False,
            "error": f"Erreur serveur: {str(e)}"
        }), 500
# ------------------ READ ------------------------
@app.route('/translations/<translation_id>', methods=['GET'])
def get_translation_route(translation_id):
    # Récupérer une traduction par ID"""
    try:
        # Utiliser la fonction get_translation
        translation = get_translation(translation_id)
        
        if not translation:
            return jsonify({"error": "Traduction non trouvée"}), 404
        
        return json_response(translation)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/translations/language/<language_id>', methods=['GET'])
def get_translations_by_language_route(language_id):
    # Récupérer les traductions par langue
    try:
        # Utiliser la fonction get_translations_by_language
        translations = get_translations_by_language(language_id)
        return json_response(translations)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/translations/<user_id>', methods=['GET'])
def get_translations_by_user_route(user_id):
    # Récupérer les traductions par utilisateur
    try:
        # Utiliser la fonction get_translations_by_user
        translations = get_translations_by_user(user_id)
        return json_response(translations)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/translations/<sentence_id>', methods=['GET'])
def get_translations_by_sentence_route(sentence_id):
    # Récupérer les traductions par phrase
    try:
        # Utiliser la fonction get_translations_by_sentence
        translations = get_translations_by_sentence(sentence_id)
        return json_response(translations)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ------------------ UPDATE ------------------------
@app.route('/translations/add', methods=['PUT'])
def add_translation_to_existing_route():
    # Ajouter une traduction à un document existant
    try:
        data = request.get_json()
        
        required_fields = ['translation_id', 'sentence_id', 'translated_text', 'contributor_id']
        if not data or any(field not in data for field in required_fields):
            return jsonify({"error": f"Champs requis: {', '.join(required_fields)}"}), 400
        
        # Utiliser la fonction add_translation_to_existing
        modified_count = add_translation_to_existing(
            data['translation_id'],
            data['sentence_id'],
            data['translated_text'],
            data['contributor_id'],
            data.get('rating')
        )
        
        if modified_count == 0:
            return jsonify({"error": "Aucune modification effectuée"}), 404
        
        return jsonify({"message": "Traduction ajoutée avec succès", "modified_count": modified_count}), 200
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/translations/update', methods=['PUT'])
def update_translation_text_route():
    # Mettre à jour le texte d'une traduction spécifique
    try:
        data = request.get_json()
        
        required_fields = ['translation_id', 'sentence_id', 'contributor_id', 'new_text']
        if not data or any(field not in data for field in required_fields):
            return jsonify({"error": f"Champs requis: {', '.join(required_fields)}"}), 400
        
        # Utiliser la fonction update_translation_text
        modified_count = update_translation_text(
            data['translation_id'],
            data['sentence_id'],
            data['contributor_id'],
            data['new_text'],
            data.get('new_rating')
        )
        
        if modified_count == 0:
            return jsonify({"error": "Aucune modification effectuée"}), 404
        
        return jsonify({"message": "Traduction mise à jour avec succès", "modified_count": modified_count}), 200
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ------------------ DELETE ------------------------

@app.route('/translations/<translation_id>', methods=['DELETE'])
def delete_translation_route(translation_id):
    try:
        deleted_count = delete_translation(translation_id)
        if deleted_count == 0: return jsonify({"error": "Non trouvé"}), 404
        return jsonify({"message": "Traduction supprimée", "deleted_count": deleted_count}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# DELETE - Remove specific translation from document
@app.route('/translations/remove', methods=['DELETE'])
def remove_translation_from_doc_route():
    try:
        data = request.get_json()
        modified_count = remove_translation_from_doc(
            data['translation_id'], data['sentence_id'], data['contributor_id']
        )
        if modified_count == 0: return jsonify({"error": "Non trouvé"}), 404
        return jsonify({"message": "Traduction supprimée", "modified_count": modified_count}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)



# ---------------------LANGUAGES COLLECTION ------------------------

#  -----------CREATE LANGUAGES ------------
@app.route('/languages', methods=['POST'])
def create_language():
    try:
        # Vérifier que la requête contient du JSON
        if not request.is_json:
            return jsonify({"error": "Le content-type doit être application/json"}), 400
        
        # Récupérer les données JSON
        data = request.get_json()
        
        # Vérifier que les données sont présentes
        if not data:
            return jsonify({"error": "Aucune donnée JSON fournie"}), 400
        
        # Extraire les paramètres
        name = data.get('name')
        small_history = data.get('small_history')  # Optionnel
        
        # Appeler la fonction add_language
        result = add_language(name, small_history)
        
        # Retourner la réponse
        return jsonify(result), 201
        
    except ValueError as e:
        # Erreur de validation (name manquant ou invalide)
        return jsonify({"error": str(e)}), 400
        
    except TypeError as e:
        # Erreur de type (small_history n'est pas une liste ou contient des non-dictionnaires)
        return jsonify({"error": str(e)}), 400
        
    except Exception as e:
        # Erreur interne du serveur
        return jsonify({"error": f"Erreur interne du serveur: {str(e)}"}), 500

#  -------------GET LANGUAGES ------------

@app.route('/languages', methods=['GET'])
def get_languages():
    try:
        # Récupérer toutes les langues
        languages = list(languages_collection.find().sort("name", 1))
        
        # Formater la réponse
        formatted_languages = []
        for lang in languages:
            language_data = {
                "id": str(lang["_id"]),
                "name": lang["name"]
            }
            # Ajouter small_history seulement s'il existe
            if "small_history" in lang:
                language_data["small_history"] = lang["small_history"]
            
            formatted_languages.append(language_data)
        
        return jsonify(formatted_languages), 200
        
    except Exception as e:
        return jsonify({"error": f"Erreur lors de la récupération: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)



#  ----------DELETE LANGUAGES -------------

from flask import Flask, request, jsonify
from db.languages_collection import delete_language_by_id
from bson import ObjectId

@app.route('/languages/<language_id>', methods=['DELETE'])
def delete_language_route(language_id):
    
    # Route DELETE pour supprimer une langue par son ID MongoDB, Exemple: DELETE /languages/657a1b2c3d4e5f6a7b8c9d0e
    try:
        # Utiliser la fonction delete_language_by_id
        success = delete_language_by_id(language_id)
        
        if success:
            return jsonify({
                "message": "Langue supprimée avec succès",
                "success": True,
                "deleted_id": language_id
            }), 200
        else:
            return jsonify({
                "error": "Langue non trouvée avec cet ID",
                "success": False,
                "id": language_id
            }), 404
            
    except ValueError as e:
        return jsonify({
            "error": str(e),
            "success": False,
            "id": language_id
        }), 400
        
    except Exception as e:
        return jsonify({
            "error": f"Erreur interne du serveur: {str(e)}",
            "success": False,
            "id": language_id
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
    
    
    
    
    
    
from flask import Flask, request, jsonify
from db.languages_collection import search_language_by_name, update_language_by_id
from bson import ObjectId
from bson.errors import InvalidId

# --------- SEARCH LANGUAGES ---------
@app.route('/languages/search/<language_name>', methods=['GET'])
def search_language_route(language_name):
    try:
        language = search_language_by_name(language_name)
        
        if language:
            return jsonify({
                "success": True,
                "found": True,
                "language": language
            }), 200
        else:
            return jsonify({
                "success": True,
                "found": False,
                "message": f"Aucune langue trouvée avec le nom '{language_name}'",
                "search_term": language_name
            }), 404
            
    except ValueError as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "search_term": language_name
        }), 400
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Erreur interne du serveur: {str(e)}",
            "search_term": language_name
        }), 500

# -------- UPDATE LANGUAGE --------
@app.route('/languages/<language_id>', methods=['PATCH'])
def update_language_route(language_id):
    try:
        # Récupérer les données du body JSON
        data = request.get_json()
        
        if not data:
            return jsonify({
                "success": False,
                "error": "Données JSON requises"
            }), 400
        
        if 'updated_data' not in data:
            return jsonify({
                "success": False,
                "error": "Le champ 'updated_data' est requis"
            }), 400
        
        updated_data = data['updated_data']
        
        # Utiliser la fonction de mise à jour
        modified_count = update_language_by_id(language_id, updated_data)
        
        return jsonify({
            "success": True,
            "modified_count": modified_count,
            "message": f"{modified_count} langue(s) modifiée(s)."
        }), 200
        
    except ValueError as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400
        
    except InvalidId:
        return jsonify({
            "success": False,
            "error": "ID de langue invalide"
        }), 400
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Erreur interne du serveur: {str(e)}"
        }), 500
        
        
        
        
        # --------------------------------------  ENDPOINT POUR LA COLLECTION AUDIO ----------------
from flask import Flask, request, jsonify, send_file
from io import BytesIO
from bson import ObjectId
from db.audio_collection import get_audio_with_sentence, create_audio, delete_audio
  
#    ---- route pour streamer /telecharger un audio ----
@app.route('/audio/stream/<audio_id>', methods=['GET'])
def stream_audio(audio_id):
    
    # Stream un fichier audio pour l'écoute directe dans le navigateur
    
    try:
        result = get_audio_with_sentence(audio_id, include_file=True)
        
        if not result['success']:
            return jsonify(result), 404
        
        if 'content' not in result['audio']:
            return jsonify({
                "success": False,
                "error": "Fichier audio non disponible"
            }), 404
        
        audio_file = BytesIO(result['audio']['content'])
        
        return send_file(
            audio_file,
            mimetype=result['audio'].get('content_type', 'audio/mpeg'),
            as_attachment=False,  # False pour streamer, True pour télécharger
            download_name=result['audio'].get('original_filename', 'audio.waptt')
        )
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Erreur lors du streaming: {str(e)}"
        }), 500
        
        

# Route GET pour récupérer un audio par son ID
@app.route('/audio/<audio_id>', methods=['GET'])
def get_audio(audio_id):
    try:
        # Vérifier si on veut inclure le fichier audio
        include_file = request.args.get('include_file', 'true').lower() == 'true'
        
        # Appeler la fonction get_audio_with_sentence
        result = get_audio_with_sentence(audio_id, include_file=include_file)
        
        if result['success']:
            # Si le fichier audio est demandé, le retourner directement
            if include_file and 'content' in result['audio']:
                return send_file(
                    BytesIO(result['audio']['content']),
                    mimetype=result['audio'].get('content_type', 'audio/mpeg'),
                    as_attachment=False,
                    download_name=result['audio'].get('original_filename', 'audio')
                )
            else:
                # Sinon retourner les métadonnées en JSON
                return jsonify(result), 200
        else:
            return jsonify(result), 404
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Erreur serveur: {str(e)}"
        }), 500

# Route POST pour créer un nouvel enregistrement audio
@app.route('/audio', methods=['POST'])
def create_audio_route():
    try:
        # Vérifier si des fichiers sont présents dans la requête
        if 'audio_file' not in request.files:
            return jsonify({
                "success": False,
                "error": "Aucun fichier audio fourni"
            }), 400
        
        # Préparer les données audio
        audio_data = {
            "user_id": request.form.get('user_id'),
            "sentence_id": request.form.get('sentence_id'),
            "language_id": request.form.get('language_id'),
            "audio_file": request.files['audio_file']
        }
        
        # Vérifier les champs obligatoires
        required_fields = ['user_id', 'sentence_id', 'language_id']
        for field in required_fields:
            if not audio_data.get(field):
                return jsonify({
                    "success": False,
                    "error": f"Champ manquant: {field}"
                }), 400
        
        # Appeler la fonction create_audio
        result = create_audio(audio_data)
        
        if result['success']:
            return jsonify(result), 201
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Erreur serveur: {str(e)}"
        }), 500

# Route DELETE pour supprimer un audio par son ID
@app.route('/audio/<audio_id>', methods=['DELETE'])
def delete_audio_route(audio_id):
    try:
        # Appeler la fonction delete_audio
        result = delete_audio(audio_id)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 404
            
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Erreur serveur: {str(e)}"
        }), 500

if __name__ == '__main__':
    app.run(debug=True)