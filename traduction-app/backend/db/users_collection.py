
from pymongo import MongoClient
from bson import ObjectId
from pymongo.errors import PyMongoError



 # Connexion à MongoDB :adaptée  en local ou via Docker
client = MongoClient("mongodb://mongodb:27017/")

# Accès à la base de données
db = client["Nihil-database"]

# Accès à la collection
users_collection = db["users"]



 # ---- ----------------ADD USER FUNCTION ---------------p
def add_user(username, email, role, language):
    new_user = {
        "username": username,
        "email": email,
        "role": role,
        "language": language
    }
    result = users_collection.insert_one(new_user)
    print(f"Utilisateur ajouté avec l'_id : {result.inserted_id}")
    return result.inserted_id
    
def add_users(users: list):
    result = users_collection.insert_many(users)
    print(f"{len(result.inserted_ids)} utilisateurs ajoutés.")
    
    


 # --------------------- UPDATE USER FUNCTION ------------------
def update_user(user_id, updates: dict):
    try:
        obj_id = ObjectId(user_id)       #Conversion en objectId
        result = users_collection.update_one(
            {"_id": obj_id},                #on cherche le user par son ID
            {"$set": updates})              #on mets a jour uniquement le champs fournis
        if result.modified_count > 0:
            return f"Utilisateur {user_id} mis a jour."
        return "Aucun utilisateur modifier (ID incorrect ou donnees identiques.)"
    except Exception as e :
        return f"Erreur: {str(e)}"
        

# -----------------DELETE  USER FUNCTION------------------
def delete_user(user_id):
    try:
        obj_id = ObjectId(user_id)
    except:
        return "ID invalide"
    result = users_collection.delete_one({"_id": obj_id})
    if result.deleted_count > 0:
        return f"Utilisateur  avec l'id {user_id}  est supprimé avec succes."
    else:
        return "Aucun utilisateur supprimé avec cet _id."
    

#   -----------------SEARCH   USER FUNCTION------------------

def search_user(search_criteria):
    try:
        # Si on recherche par ID
        if "_id" in search_criteria:
            try:
                search_criteria["_id"] = ObjectId(search_criteria["_id"])
            except:
                # Si l'ID est invalide, on le retire des critères
                del search_criteria["_id"]
                print("ID MongoDB invalide, recherche sur les autres critères")
        # Recherche dans la collection
        users = list(users_collection.find(search_criteria))
        # Conversion des ObjectId en strings pour le JSON
        for user in users:
            user["_id"] = str(user["_id"])
        return users
    except Exception as e:
        print(f"Erreur de recherche: {str(e)}")
        raise


