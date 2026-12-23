# language: fr
# Exemples de la spécification du socle, SOC-RG-07. Le troisième exemple
# (calendrier où un jour manque) sera ajouté avec PGSOCACT, étape 5.
@SOC-RG-07
Fonctionnalité: Jours où T2 est normalement ouvert

  Scénario: Un jeudi ordinaire
    Quand on interroge le calendrier normal pour le 25/03/2027
    Alors le jour est ouvrable

  Scénario: Le long week-end de Pâques
    Quand on cherche le jour ouvrable qui suit le 25/03/2027
    Alors on obtient le 30/03/2027
