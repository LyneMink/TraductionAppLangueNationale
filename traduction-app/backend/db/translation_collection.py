from pymongo import MongoClient, ReturnDocument
from bson import ObjectId
from pymongo.errors import PyMongoError
from db.users_collection import users_collection   # pour la fonction update_user
from db.users_collection import search_user
from pymongo.errors import PyMongoError
from db.sentences_collection import sentences_collection   # pour la fonction update_user
from db.languages_collection import languages_collection
from datetime import datetime, timezone





 # Connexion à MongoDB :adaptée  en local ou via Docker
client = MongoClient("mongodb://mongodb:27017/")

# Accès à la base de données
db = client["Nihil-database"]

# Accès aux collections
users_collection = db["users"]
sentences_collection = db["sentences"]
language_collection = db["languages"]
translation_collection = db["translations"]


#------ Fonctions de vérification -----

def check_sentence_exists(sentence_id):
    #Vérifie si la phrase existe dans la collection sentences
    return sentences_collection.find_one({"_id": ObjectId(sentence_id)}) is not None

def check_user_exists(user_id):
   # Vérifie si l'utilisateur existe dans la collection users
    return users_collection.find_one({"_id": ObjectId(user_id)}) is not None

def check_language_exists(language_id):
    #Vérifie si la langue existe dans la collection languages
    return language_collection.find_one({"_id": ObjectId(language_id)}) is not None




 #-----Fonctions CRUD--------
 
# ------------------CREATE------------------------
def create_translation(target_language_id, translations_data):
    
    # Crée une nouvelle entrée de traduction
    # translations_data: dictionnaire avec sentence_id, translated_text, user_id
    
    try:
        print(f"Creating translation with: {target_language_id}, {translations_data}")
        
        # VÉRIFICATION que c'est un dictionnaire
        if not isinstance(translations_data, dict):
            print(f" translations_data n'est pas un dictionnaire: {type(translations_data)} - {translations_data}")
            raise ValueError("translations_data doit être un dictionnaire")
        
        # EXTRACTION des valeurs du dictionnaire
        sentence_id = translations_data.get('sentence_id')
        translated_text = translations_data.get('translated_text')
        user_id = translations_data.get('user_id')
        
        print(f"Données extraites: sentence_id={sentence_id}, translated_text={translated_text}, user_id={user_id}")
        
        # VALIDATION des champs requis
        if not all([sentence_id, translated_text, user_id]):
            missing = []
            if not sentence_id: missing.append('sentence_id')
            if not translated_text: missing.append('translated_text')
            if not user_id: missing.append('user_id')
            raise ValueError(f"Champs manquants: {', '.join(missing)}")
        
        # Préparer les données de translation - UN SEUL ÉLÉMENT DANS LA LISTE
        translation_item = {
            "sentence_id": ObjectId(sentence_id),
            "translated_text": translated_text,
            "contributor_id": ObjectId(user_id),  # Assuming user_id is the contributor
            "translation_date": datetime.now(timezone.utc),
            "rating": translations_data.get('rating', None)  # Optionnel
        }
        
        # Créer le document
        translation_doc = {
            "target_language": ObjectId(target_language_id),
            "translations": [translation_item],  # Liste avec un seul élément
            "created_at": datetime.now(timezone.utc)
        }
        
        print(f"Document à insérer: {translation_doc}")
        
        result = translation_collection.insert_one(translation_doc)
        print(f" Traduction créée avec ID: {result.inserted_id}")
        
        return result.inserted_id
        
    except Exception as e:
        print(f" Erreur dans create_translation: {str(e)}")
        import traceback
        traceback.print_exc()
        raise
    


# ----------------------------READ ------------------------------------
def get_translation(translation_id):
    # Récupère une translation par son ID
    return translation_collection.find_one({"_id": ObjectId(translation_id)})

def get_translations_by_language(language_id):
    # Récupère toutes les translations pour une langue spécifique
    return list(translation_collection.find({"target_language": ObjectId(language_id)}))

def get_translations_by_user(user_id):
    # Récupère toutes les translations d'un utilisateur spécifique
    return list(translation_collection.find({
        "translations.contributor_id": ObjectId(user_id)
    }))

def get_translations_by_sentence(sentence_id):
    # Récupère toutes les translations pour une phrase spécifique
    return list(translation_collection.find({
        "translations.sentence_id": ObjectId(sentence_id)
    }))
    
    

# ----------------------------- UPDATE -----------------------------
def add_translation_to_existing(translation_id, sentence_id, translated_text, contributor_id, rating=None):
    
    # Ajoute une nouvelle translation à un document existant
    
    # Vérifier les références
    if not check_sentence_exists(sentence_id):
        raise ValueError(f"La phrase avec l'ID {sentence_id} n'existe pas")
    if not check_user_exists(contributor_id):
        raise ValueError(f"L'utilisateur avec l'ID {contributor_id} n'existe pas")
    
    new_translation = {
        "sentence_id": ObjectId(sentence_id),
        "translated_text": translated_text,
        "contributor_id": ObjectId(contributor_id),
        "translation_date": datetime.now(timezone.utc),
        "rating": rating
    }
    
    result = translation_collection.update_one(
        {"_id": ObjectId(translation_id)},
        {
            "$push": {"translations": new_translation},
            "$set": {"updated_at": datetime.now(timezone.utc)}
        }
    )
    
    return result.modified_count

def update_translation_text(translation_id, sentence_id, contributor_id, new_text, new_rating=None):
    
    # Met à jour le texte d'une translation spécifique
    
    update_data = {
        "translations.$.translated_text": new_text,
        "translations.$.translation_date": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    }
    
    if new_rating is not None:
        update_data["translations.$.rating"] = new_rating
    
    result = translation_collection.update_one(
        {
            "_id": ObjectId(translation_id),
            "translations": {
                "$elemMatch": {
                    "sentence_id": ObjectId(sentence_id),
                    "contributor_id": ObjectId(contributor_id)
                }
            }
        },
        {"$set": update_data}
    )
    
    return result.modified_count


# ---------------------- DELETE  -----------------------------------

def delete_translation(translation_id):
    # Supprime complètement un document de traduction
    result = translation_collection.delete_one({"_id": ObjectId(translation_id)})
    return result.deleted_count

def remove_translation_from_doc(translation_id, sentence_id, contributor_id):
    
    # Supprime une traduction spécifique d'un document
    result = translation_collection.update_one(
        {"_id": ObjectId(translation_id)},
        {
            "$pull": {
                "translations": {
                    "sentence_id": ObjectId(sentence_id),
                    "contributor_id": ObjectId(contributor_id)
                }
            },
            "$set": {"updated_at": datetime.now(timezone.utc)}
        }
    )
    
    return result.modified_count