from django.urls import path
from . import views

urlpatterns = [
    # Page d'accueil
    path('', views.liste_salles, name='home'),
    
    # Bâtiments
    path('batiments/', views.liste_batiments, name='liste_batiments'),
    path('batiments/ajouter/', views.ajouter_batiment, name='ajouter_batiment'),
    path('batiments/<uid>/modifier/', views.modifier_batiment, name='modifier_batiment'),
    path('batiments/<uid>/supprimer/', views.supprimer_batiment, name='supprimer_batiment'),
    
    # Équipements
    path('equipements/', views.liste_equipements, name='liste_equipements'),
    path('equipements/ajouter/', views.ajouter_equipement, name='ajouter_equipement'),
    path('equipements/<uid>/modifier/', views.modifier_equipement, name='modifier_equipement'),
    path('equipements/<uid>/supprimer/', views.supprimer_equipement, name='supprimer_equipement'),
    
    # Salles
    path('salles/', views.liste_salles, name='liste_salles'),
    path('salles/ajouter/', views.ajouter_salle, name='ajouter_salle'),
    path('salles/<uid>/modifier/', views.modifier_salle, name='modifier_salle'),
    path('salles/<uid>/supprimer/', views.supprimer_salle, name='supprimer_salle'),
    
    # Réservations
    path('reservations/', views.liste_reservations, name='liste_reservations'),
    path('reservations/ajouter/', views.ajouter_reservation, name='ajouter_reservation'),
    path('reservations/<uid>/modifier/', views.modifier_reservation, name='modifier_reservation'),
    path('reservations/<uid>/supprimer/', views.supprimer_reservation, name='supprimer_reservation'),
]