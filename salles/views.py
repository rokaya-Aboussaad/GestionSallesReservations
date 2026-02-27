from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Salle, Reservation, Batiment, Equipement
from datetime import datetime
from django.utils import timezone


# ========== FONCTIONS UTILITAIRES ==========

def verifier_disponibilite(salle, date_debut, date_fin, reservation_uid=None):
    """Vérifie si une salle est disponible pour un créneau donné"""
    if timezone.is_naive(date_debut):
        date_debut = timezone.make_aware(date_debut)
    if timezone.is_naive(date_fin):
        date_fin = timezone.make_aware(date_fin)
    
    reservations = salle.reservations.all()
    conflits = []
    
    for res in reservations:
        if reservation_uid and res.uid == reservation_uid:
            continue
        
        # Ignorer les réservations annulées
        if res.statut == "Annulée":
            continue
            
        res_date_debut = res.date_debut
        res_date_fin = res.date_fin
        if timezone.is_naive(res_date_debut):
            res_date_debut = timezone.make_aware(res_date_debut)
        if timezone.is_naive(res_date_fin):
            res_date_fin = timezone.make_aware(res_date_fin)
        
        if (date_debut < res_date_fin) and (date_fin > res_date_debut):
            conflits.append(res)
    
    return len(conflits) == 0, conflits


# ========== VUES BÂTIMENTS ==========

def liste_batiments(request):
    batiments = Batiment.nodes.all()
    
    for bat in batiments:
        bat.nb_salles = len(bat.salles.all())
    
    return render(request, 'batiments/liste.html', {'batiments': batiments})


def ajouter_batiment(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        description = request.POST.get('description', '')
        
        batiment = Batiment(nom=nom, description=description)
        batiment.save()
        messages.success(request, f'✅ Le bâtiment "{nom}" a été ajouté avec succès !')
        return redirect('liste_batiments')
    
    return render(request, 'batiments/ajouter.html')


def modifier_batiment(request, uid):
    batiment = Batiment.nodes.get(uid=uid)
    
    if request.method == 'POST':
        batiment.nom = request.POST.get('nom')
        batiment.description = request.POST.get('description', '')
        batiment.save()
        messages.success(request, f'✅ Le bâtiment "{batiment.nom}" a été modifié avec succès !')
        return redirect('liste_batiments')
    
    return render(request, 'batiments/modifier.html', {'batiment': batiment})


def supprimer_batiment(request, uid):
    batiment = Batiment.nodes.get(uid=uid)
    nom = batiment.nom
    
    # Vérifier s'il y a des salles
    salles = batiment.salles.all()
    if salles:
        messages.error(request, f'❌ Impossible de supprimer le bâtiment "{nom}" ! Il contient {len(salles)} salle(s).')
        return redirect('liste_batiments')
    
    batiment.delete()
    messages.success(request, f'✅ Le bâtiment "{nom}" a été supprimé avec succès !')
    return redirect('liste_batiments')


# ========== VUES ÉQUIPEMENTS ==========

def liste_equipements(request):
    equipements = Equipement.nodes.all()
    
    for equip in equipements:
        equip.nb_salles = len(equip.salles.all())
    
    return render(request, 'equipements/liste.html', {'equipements': equipements})


def ajouter_equipement(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        description = request.POST.get('description', '')
        
        equipement = Equipement(nom=nom, description=description)
        equipement.save()
        messages.success(request, f'✅ L\'équipement "{nom}" a été ajouté avec succès !')
        return redirect('liste_equipements')
    
    return render(request, 'equipements/ajouter.html')


def modifier_equipement(request, uid):
    equipement = Equipement.nodes.get(uid=uid)
    
    if request.method == 'POST':
        equipement.nom = request.POST.get('nom')
        equipement.description = request.POST.get('description', '')
        equipement.save()
        messages.success(request, f'✅ L\'équipement "{equipement.nom}" a été modifié avec succès !')
        return redirect('liste_equipements')
    
    return render(request, 'equipements/modifier.html', {'equipement': equipement})


def supprimer_equipement(request, uid):
    equipement = Equipement.nodes.get(uid=uid)
    nom = equipement.nom
    equipement.delete()
    messages.success(request, f'✅ L\'équipement "{nom}" a été supprimé avec succès !')
    return redirect('liste_equipements')


# ========== VUES SALLES ==========

def liste_salles(request):
    salles = Salle.nodes.all()
    
    for salle in salles:
        salle.batiment_obj = salle.get_batiment()
        salle.equipements_list = salle.get_equipements()
        reservations = [r for r in salle.reservations.all() if r.statut != "Annulée"]
        salle.reservations_count = len(reservations)
        salle.has_reservations = salle.reservations_count > 0
    
    return render(request, 'salles/liste.html', {'salles': salles})


def ajouter_salle(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        capacite = request.POST.get('capacite')
        etage = request.POST.get('etage', 0)
        type_salle = request.POST.get('type_salle', 'Standard')
        batiment_uid = request.POST.get('batiment')
        equipements_uids = request.POST.getlist('equipements')
        
        # Créer la salle
        salle = Salle(
            nom=nom, 
            capacite=int(capacite), 
            etage=int(etage),
            type_salle=type_salle
        )
        salle.save()
        
        # Lier au bâtiment
        if batiment_uid:
            batiment = Batiment.nodes.get(uid=batiment_uid)
            salle.batiment.connect(batiment)
        
        # Lier aux équipements
        for equip_uid in equipements_uids:
            equipement = Equipement.nodes.get(uid=equip_uid)
            salle.equipements.connect(equipement)
        
        messages.success(request, f'✅ La salle "{nom}" a été ajoutée avec succès !')
        return redirect('liste_salles')
    
    batiments = Batiment.nodes.all()
    equipements = Equipement.nodes.all()
    return render(request, 'salles/ajouter.html', {
        'batiments': batiments,
        'equipements': equipements
    })


def modifier_salle(request, uid):
    salle = Salle.nodes.get(uid=uid)
    
    if request.method == 'POST':
        salle.capacite = int(request.POST.get('capacite'))
        salle.etage = int(request.POST.get('etage', 0))
        salle.type_salle = request.POST.get('type_salle', 'Standard')
        batiment_uid = request.POST.get('batiment')
        equipements_uids = request.POST.getlist('equipements')
        
        salle.save()
        
        # Mettre à jour le bâtiment
        ancien_batiment = salle.get_batiment()
        if batiment_uid:
            nouveau_batiment = Batiment.nodes.get(uid=batiment_uid)
            if ancien_batiment:
                salle.batiment.disconnect(ancien_batiment)
            salle.batiment.connect(nouveau_batiment)
        
        # Mettre à jour les équipements
        anciens_equipements = salle.get_equipements()
        for equip in anciens_equipements:
            salle.equipements.disconnect(equip)
        
        for equip_uid in equipements_uids:
            equipement = Equipement.nodes.get(uid=equip_uid)
            salle.equipements.connect(equipement)
        
        messages.success(request, f'✅ La salle "{salle.nom}" a été modifiée avec succès !')
        return redirect('liste_salles')
    
    batiments = Batiment.nodes.all()
    equipements = Equipement.nodes.all()
    salle.batiment_actuel = salle.get_batiment()
    salle.equipements_actuels = salle.get_equipements()
    
    return render(request, 'salles/modifier.html', {
        'salle': salle,
        'batiments': batiments,
        'equipements': equipements
    })


def supprimer_salle(request, uid):
    salle = Salle.nodes.get(uid=uid)
    nom_salle = salle.nom
    
    reservations = [r for r in salle.reservations.all() if r.statut != "Annulée"]
    
    if reservations:
        count = len(reservations)
        messages.error(
            request, 
            f'❌ Impossible de supprimer la salle "{nom_salle}" !\n\n'
            f'Cette salle possède {count} réservation(s) active(s).\n'
            f'Veuillez d\'abord annuler toutes les réservations associées.'
        )
        return redirect('liste_salles')
    
    salle.delete()
    messages.success(request, f'✅ La salle "{nom_salle}" a été supprimée avec succès !')
    return redirect('liste_salles')


# ========== VUES RÉSERVATIONS ==========

def liste_reservations(request):
    reservations = Reservation.nodes.all()
    
    for res in reservations:
        res.salle_obj = res.get_salle()
    
    return render(request, 'reservations/liste.html', {'reservations': reservations})


def ajouter_reservation(request):
    if request.method == 'POST':
        titre = request.POST.get('titre')
        date_debut = request.POST.get('date_debut')
        date_fin = request.POST.get('date_fin')
        responsable = request.POST.get('responsable')
        statut = request.POST.get('statut', 'Confirmée')
        salle_uid = request.POST.get('salle')
        
        date_debut_dt = datetime.fromisoformat(date_debut)
        date_fin_dt = datetime.fromisoformat(date_fin)
        
        if date_fin_dt <= date_debut_dt:
            messages.error(request, '❌ La date de fin doit être après la date de début !')
            salles = Salle.nodes.all()
            return render(request, 'reservations/ajouter.html', {
                'salles': salles,
                'form_data': request.POST
            })
        
        salle = Salle.nodes.get(uid=salle_uid)
        disponible, conflits = verifier_disponibilite(salle, date_debut_dt, date_fin_dt)
        
        if not disponible:
            message_erreur = f'❌ La salle "{salle.nom}" est déjà réservée pour ce créneau !\n\n'
            message_erreur += 'Réservations en conflit :\n'
            for conflit in conflits:
                message_erreur += f'• "{conflit.titre}" du {conflit.date_debut.strftime("%d/%m/%Y %H:%M")} au {conflit.date_fin.strftime("%d/%m/%Y %H:%M")}\n'
            
            messages.error(request, message_erreur)
            salles = Salle.nodes.all()
            return render(request, 'reservations/ajouter.html', {
                'salles': salles,
                'form_data': request.POST
            })
        
        reservation = Reservation(
            titre=titre,
            date_debut=date_debut_dt,
            date_fin=date_fin_dt,
            responsable=responsable,
            statut=statut
        )
        reservation.save()
        reservation.salle.connect(salle)
        
        messages.success(request, f'✅ La réservation "{titre}" a été créée avec succès !')
        return redirect('liste_reservations')
    
    salles = Salle.nodes.all()
    return render(request, 'reservations/ajouter.html', {'salles': salles})


def modifier_reservation(request, uid):
    reservation = Reservation.nodes.get(uid=uid)
    
    if request.method == 'POST':
        titre = request.POST.get('titre')
        date_debut = request.POST.get('date_debut')
        date_fin = request.POST.get('date_fin')
        responsable = request.POST.get('responsable')
        statut = request.POST.get('statut', 'Confirmée')
        salle_uid = request.POST.get('salle')
        
        date_debut_dt = datetime.fromisoformat(date_debut)
        date_fin_dt = datetime.fromisoformat(date_fin)
        
        if date_fin_dt <= date_debut_dt:
            messages.error(request, '❌ La date de fin doit être après la date de début !')
            salles = Salle.nodes.all()
            return render(request, 'reservations/modifier.html', {
                'reservation': reservation,
                'salles': salles
            })
        
        nouvelle_salle = Salle.nodes.get(uid=salle_uid)
        disponible, conflits = verifier_disponibilite(nouvelle_salle, date_debut_dt, date_fin_dt, uid)
        
        if not disponible:
            message_erreur = f'❌ La salle "{nouvelle_salle.nom}" est déjà réservée pour ce créneau !\n\n'
            message_erreur += 'Réservations en conflit :\n'
            for conflit in conflits:
                message_erreur += f'• "{conflit.titre}" du {conflit.date_debut.strftime("%d/%m/%Y %H:%M")} au {conflit.date_fin.strftime("%d/%m/%Y %H:%M")}\n'
            
            messages.error(request, message_erreur)
            salles = Salle.nodes.all()
            return render(request, 'reservations/modifier.html', {
                'reservation': reservation,
                'salles': salles
            })
        
        reservation.titre = titre
        reservation.date_debut = date_debut_dt
        reservation.date_fin = date_fin_dt
        reservation.responsable = responsable
        reservation.statut = statut
        reservation.save()
        
        ancienne_salle = reservation.get_salle()
        if ancienne_salle and ancienne_salle.uid != salle_uid:
            reservation.salle.disconnect(ancienne_salle)
            reservation.salle.connect(nouvelle_salle)
        elif not ancienne_salle:
            reservation.salle.connect(nouvelle_salle)
        
        messages.success(request, f'✅ La réservation "{titre}" a été modifiée avec succès !')
        return redirect('liste_reservations')
    
    salles = Salle.nodes.all()
    reservation.salle_actuelle = reservation.get_salle()
    
    return render(request, 'reservations/modifier.html', {
        'reservation': reservation,
        'salles': salles
    })


def supprimer_reservation(request, uid):
    reservation = Reservation.nodes.get(uid=uid)
    titre = reservation.titre
    reservation.delete()
    messages.success(request, f'✅ La réservation "{titre}" a été supprimée avec succès !')
    return redirect('liste_reservations')