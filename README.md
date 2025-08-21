# Documentation projet
Explorateur de Généalogie
Cet outil est une application web interactive conçue pour visualiser et explorer les liens généalogiques entre des individus. Il permet aux utilisateurs de rechercher des personnes par leur nom ou par leur numéro d'acte de naissance, puis de visualiser les relations familiales dans un graphique dynamique et facile à naviguer.

Fonctionnalités Clés
Recherche de Personnes : Les utilisateurs peuvent trouver des individus de deux manières :

En utilisant le nom complet et la date de naissance.

En utilisant un numéro d'acte de naissance unique pour une recherche plus précise.

Visualisation Dynamique : Les résultats de la recherche sont affichés sous la forme d'un arbre généalogique interactif, généré avec D3.js.

Exploration en Profondeur : En cliquant sur un nœud (une personne), l'utilisateur peut étendre le graphique pour découvrir les relations supplémentaires (parents, enfants, conjoints).

Détails en Temps Réel : Une fenêtre d'information affiche les détails clés de la personne sélectionnée, tels que le lieu de naissance, la date de décès et la profession.

Technologies Utilisées
Frontend :

React.js : Pour la construction de l'interface utilisateur.

D3.js : Pour la création du graphique de visualisation de données.

Tailwind CSS & Shadcn/ui : Pour un style moderne, réactif et cohérent.

Backend :

L'application s'appuie sur une API (../api/graph) pour la récupération des données des individus et de leurs relations.