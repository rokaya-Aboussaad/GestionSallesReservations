#!/usr/bin/env python
"""
Script pour tester la création de relations Neo4j
Exécuter avec : python manage.py shell < test_relations.py
Ou copier-coller dans : python manage.py shell
"""

from salles.models import Salle, Reservation
from datetime import datetime
from django.utils import timezone

def nettoyer_base():
    """Supprimer toutes les données"""
    print("🗑️  Nettoyage de la base...")
    for r in Reservation.nodes.all():
        r.delete()
    for s in Salle.nodes.all():
        s.delete()
    print("✅ Base nettoyée\n")

def creer_test_data():
    """Créer des données de test avec relations"""
    print("📝 Création des données de test...\n")
    
    # 1. Créer les salles
    print("1️⃣ Création des salles...")
    salle_a = Salle(nom="Salle A", capacite=30, batiment="Bâtiment Principal")
    salle_a.save()
    print(f"   ✅ Salle créée : {salle_a.nom} (UID: {salle_a.uid})")
    
    salle_b = Salle(nom="Salle B", capacite=50, batiment="Bâtiment Principal")
    salle_b.save()
    print(f"   ✅ Salle créée : {salle_b.nom} (UID: {salle_b.uid})\n")
    
    # 2. Créer une réservation
    print("2️⃣ Création d'une réservation...")
    date_debut = timezone.now()
    date_fin = timezone.now().replace(hour=date_debut.hour + 2)
    
    reservation = Reservation(
        titre="Réunion de test",
        date_debut=date_debut,
        date_fin=date_fin,
        responsable="Test User"
    )
    reservation.save()
    print(f"   ✅ Réservation créée : {reservation.titre} (UID: {reservation.uid})")
    
    # 3. CRUCIAL : Créer la relation
    print("\n3️⃣ Création de la relation RESERVED_IN...")
    try:
        reservation.salle.connect(salle_a)
        print(f"   ✅ Relation créée : '{reservation.titre}' → '{salle_a.nom}'")
    except Exception as e:
        print(f"   ❌ ERREUR lors de la création de la relation : {e}")
        return
    
    # 4. Vérifier la relation
    print("\n4️⃣ Vérification de la relation...")
    salle_liee = reservation.salle.single()
    if salle_liee:
        print(f"   ✅ Relation confirmée : La réservation est bien liée à '{salle_liee.nom}'")
    else:
        print(f"   ❌ ERREUR : Aucune salle liée à la réservation !")
        return
    
    # 5. Vérifier depuis la salle
    print("\n5️⃣ Vérification inverse (depuis la salle)...")
    reservations_salle = salle_a.reservations.all()
    print(f"   📊 Salle '{salle_a.nom}' a {len(reservations_salle)} réservation(s)")
    for r in reservations_salle:
        print(f"      • {r.titre}")
    
    # 6. Créer une deuxième réservation pour la même salle
    print("\n6️⃣ Création d'une 2ème réservation...")
    reservation2 = Reservation(
        titre="Formation Python",
        date_debut=date_fin,
        date_fin=date_fin.replace(hour=date_fin.hour + 3),
        responsable="Formateur"
    )
    reservation2.save()
    reservation2.salle.connect(salle_a)
    print(f"   ✅ 2ème réservation créée et liée à '{salle_a.nom}'")
    
    # 7. Créer une réservation pour la salle B
    print("\n7️⃣ Création d'une réservation pour Salle B...")
    reservation3 = Reservation(
        titre="Conférence",
        date_debut=date_debut,
        date_fin=date_fin,
        responsable="Directeur"
    )
    reservation3.save()
    reservation3.salle.connect(salle_b)
    print(f"   ✅ Réservation créée et liée à '{salle_b.nom}'")
    
    print("\n" + "="*60)
    print("🎉 SUCCÈS ! Toutes les relations sont créées")
    print("="*60)

def afficher_statistiques():
    """Afficher les statistiques"""
    print("\n📊 STATISTIQUES FINALES\n")
    
    salles = Salle.nodes.all()
    print(f"Nombre de salles : {len(salles)}")
    for salle in salles:
        reservations = salle.reservations.all()
        print(f"  • {salle.nom} : {len(reservations)} réservation(s)")
    
    print()
    reservations = Reservation.nodes.all()
    print(f"Nombre de réservations : {len(reservations)}")
    for res in reservations:
        salle = res.get_salle()
        salle_nom = salle.nom if salle else "⚠️ AUCUNE SALLE"
        print(f"  • {res.titre} → {salle_nom}")

def afficher_requetes_cypher():
    """Afficher les requêtes Cypher à tester"""
    print("\n" + "="*60)
    print("🔍 REQUÊTES CYPHER À TESTER DANS NEO4J BROWSER")
    print("="*60 + "\n")
    
    print("1️⃣ Voir toutes les relations :")
    print("   MATCH (r:Reservation)-[rel:RESERVED_IN]->(s:Salle)")
    print("   RETURN r, rel, s")
    print()
    
    print("2️⃣ Voir tout le graphe :")
    print("   MATCH (n) RETURN n")
    print()
    
    print("3️⃣ Compter les relations :")
    print("   MATCH ()-[r:RESERVED_IN]->() RETURN COUNT(r)")
    print()
    
    print("4️⃣ Réservations par salle :")
    print("   MATCH (s:Salle)<-[rel:RESERVED_IN]-(r:Reservation)")
    print("   RETURN s.nom, COUNT(r) AS nb_reservations")
    print()

# ========== EXÉCUTION ==========
print("🚀 SCRIPT DE TEST DES RELATIONS NEO4J")
print("="*60 + "\n")

# Nettoyer
nettoyer_base()

# Créer les données de test
creer_test_data()

# Afficher les stats
afficher_statistiques()

# Afficher les requêtes Cypher
afficher_requetes_cypher()

print("\n✅ Script terminé ! Vérifiez Neo4j Browser maintenant.")