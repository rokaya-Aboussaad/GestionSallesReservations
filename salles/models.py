from neomodel import (
    StructuredNode, StringProperty, IntegerProperty, 
    DateTimeProperty, RelationshipTo, RelationshipFrom, 
    UniqueIdProperty, Relationship
)


class Batiment(StructuredNode):
    """Modèle pour les bâtiments"""
    uid = UniqueIdProperty()
    nom = StringProperty(unique_index=True, required=True)
    description = StringProperty(default="")
    
    # Relations
    salles = RelationshipFrom('Salle', 'SITUE_DANS')
    
    def __str__(self):
        return self.nom


class Equipement(StructuredNode):
    """Modèle pour les équipements"""
    uid = UniqueIdProperty()
    nom = StringProperty(unique_index=True, required=True)
    description = StringProperty(default="")
    
    # Relation inverse avec Salle
    salles = RelationshipFrom('Salle', 'POSSEDE')
    
    def __str__(self):
        return self.nom


class Salle(StructuredNode):
    """Modèle pour les salles"""
    uid = UniqueIdProperty()
    nom = StringProperty(unique_index=True, required=True)
    capacite = IntegerProperty(required=True)
    etage = IntegerProperty(default=0)
    type_salle = StringProperty(default="Standard")  # Ex: Amphithéâtre, Salle de réunion, Laboratoire
    
    # Relations
    batiment = RelationshipTo(Batiment, 'SITUE_DANS')
    equipements = RelationshipTo(Equipement, 'POSSEDE')
    reservations = RelationshipFrom('Reservation', 'RESERVE')
    
    def __str__(self):
        return self.nom
    
    def get_batiment(self):
        """Récupère le bâtiment de cette salle"""
        try:
            return self.batiment.single()
        except:
            return None
    
    @property
    def batiment_nom(self):
        """Retourne le nom du bâtiment"""
        bat = self.get_batiment()
        return bat.nom if bat else "Non défini"
    
    def get_equipements(self):
        """Récupère tous les équipements de la salle"""
        return self.equipements.all()
    
    def ajouter_equipement(self, equipement):
        """Ajoute un équipement à la salle"""
        if not self.equipements.is_connected(equipement):
            self.equipements.connect(equipement)
    
    def retirer_equipement(self, equipement):
        """Retire un équipement de la salle"""
        if self.equipements.is_connected(equipement):
            self.equipements.disconnect(equipement)


class Reservation(StructuredNode):
    """Modèle pour les réservations"""
    uid = UniqueIdProperty()
    titre = StringProperty(required=True)
    date_debut = DateTimeProperty(required=True)
    date_fin = DateTimeProperty(required=True)
    statut = StringProperty(default="Confirmée")  # Ex: Confirmée, En attente, Annulée
    responsable = StringProperty(required=True)
    
    # Relation avec Salle
    salle = RelationshipTo(Salle, 'RESERVE')
    
    def __str__(self):
        return self.titre
    
    def get_salle(self):
        """Récupère la salle réservée"""
        try:
            return self.salle.single()
        except:
            return None
    
    @property
    def salle_nom(self):
        """Retourne le nom de la salle réservée"""
        salle = self.get_salle()
        return salle.nom if salle else "Sans salle"