# modele.py · MIA 506, journée 2 · votre preparer() (étape 2) et votre predire_v2() (étape 6), rassemblés par la page du cours.
# Le service app.py (version 2) importe ce fichier : il charge l’artefact marqué production dans registre.json et répond. Il n’entraîne rien.

# ---------------- preparer() ----------------
# Votre code de la journée 1, retrouvé sur cet ordinateur. Relisez-le.
def preparer(d):
    d = d.copy()
    d["date_heure"] = pd.to_datetime(d["date_heure"])     # sur le serveur, la date arrive comme un texte
    X = pd.DataFrame(index=d.index)
    X["montant_fcfa"] = d["montant_fcfa"]
    X["nouvel_appareil"] = d["nouvel_appareil"]
    # Ajoutez ici au moins trois variables.
    X["nouveau_beneficiaire"] = d["nouveau_beneficiaire"]
    X["nuit"] = (d["date_heure"].dt.hour < 6).astype(int)
    # une colonne qui vaut 1 quand l'opération est un envoi, 0 sinon 
    X["est_envoi"] = (d["type_operation"] == "envoi").astype(int)
    # une colonne qui vaut 1 quand l'opération est un envoi, 0 sinon
    X["est_envoi"] = (d["type_operation"] == "envoi").astype(int)
  

    return X

# ---------------- le chargement et predire_v2() ----------------
import json, joblib
import pandas as pd
# + les autres imports dont ton preparer() a besoin (numpy, etc.)

VARIABLES_BRUTES = ["date_heure", "type_operation", "montant_fcfa", "solde_avant_fcfa",
                    "anciennete_compte_jours", "nb_operations_24h", "nouveau_beneficiaire", "nouvel_appareil"]

# ---- colle ici ta fonction preparer() de l'étape 2, telle quelle ----
# def preparer(df): ...

def charger_production(chemin_registre="registre.json"):
    """Lit le registre, trouve l'entrée en production, charge et rend l'artefact (le dictionnaire enregistré)."""
    with open(chemin_registre) as f:
        registre = json.load(f)
    entree = next(e for e in registre if e["stade"] == "production")
    return joblib.load(entree["fichier"])

ART = charger_production()

def predire_v2(operation):
    manquants = [c for c in VARIABLES_BRUTES if c not in operation]
    if manquants:
        return {"erreur": "champs manquants : " + ", ".join(manquants), "version": ART["version"]}
    X = preparer(pd.DataFrame([operation]))
    if list(X.columns) != ART["variables"]:
        return {"erreur": "variables inattendues : " + ", ".join(map(str, X.columns)),
                "version": ART["version"]}
    p = float(ART["modele"].predict_proba(X)[0, 1])
    return {"probabilite_fraude": round(p, 3),
            "decision": "bloquer" if p >= ART["seuil"] else "accepter",
            "version": ART["version"]}

# ... les deux opérations de test et les assert restent identiques
