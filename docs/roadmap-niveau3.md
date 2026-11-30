# Feuille de route — Niveau 3 : commerce en ligne complet

Inspiré de l'app « Teranga Digital · PME & Artisans » (Wave & Orange Money,
facturation NINEA, dashboard rentabilité), transposé à l'architecture
existante de my_vitrine (Django 5.2, PostgreSQL Neon, Render).

## État actuel du socle

| Brique | État |
|---|---|
| Boutiques multi-vendeurs (`Shop`, vendeur `user_type='vendor'`) | ✅ |
| Catalogue (`Product`, catégories, stocks, vedettes) | ✅ |
| Panier client (`Cart`, `CartItem`) | ✅ |
| Commande (`Order`) avec livraison, `payment_method`, `transaction_id`, `is_paid` | ✅ |
| Lien commande → produits (`OrderItem`) | ❌ à créer |
| Paiement mobile (Wave / Orange Money) | ❌ à brancher |
| Facture NINEA (PDF) | ❌ à créer |
| Dashboard rentabilité vendeur | ❌ à créer |
| Notifications WhatsApp | Partiel (vitrine statique Africa_Style) |

## Phase 1 — Commandes réelles (fondation, ~1 semaine)

1. **Modèle `OrderItem`** (`shops/models.py`) : `order`, `product`,
   `quantity`, `unit_price` (figé à la commande), propriété `total`.
   Migration + décrément du stock à la validation.
2. **Tunnel de commande** : transformation du panier en `Order` +
   `OrderItem`s, formulaire de livraison existant conservé.
3. **Page de confirmation** vendeur et client avec récapitulatif.

## Phase 2 — Paiement mobile money (~2 semaines)

1. **Choix de l'agrégateur** : PayDunya (référence au Sénégal, Wave +
   Orange Money + cartes en une intégration) ou CinetPay (couverture
   régionale plus large). Les deux facturent à la transaction (~2-3 %),
   pas d'abonnement.
2. **Modèle `PaymentAttempt`** : `order`, `provider`, `amount`, `status`
   (`pending/paid/failed`), `provider_ref`, horodatages.
3. **Flux** : checkout → création `PaymentAttempt` → redirection
   URL de paiement de l'agrégateur → callback (webhook signé, vérifié)
   → `Order.is_paid = True`, `transaction_id`, décrément stock,
   email/WhatsApp de confirmation.
4. **Sécurité** : clés API dans les variables d'environnement Render
   (`PAYDUNYA_MASTER_KEY`, `PAYDUNYA_PRIVATE_KEY`, `PAYDUNYA_TOKEN`),
   jamais dans le dépôt ; idempotence du webhook ; tests sur sandbox
   PayDunya avant mise en production.

## Phase 3 — Facturation NINEA (~1 semaine)

1. Champs `ninea` sur `Shop` (saisi par le vendeur, vérifié à la main).
2. **Numérotation des factures** : séquence par boutique
   `FAC-{boutique}-{année}-{n°}` avec compteur en base.
3. **PDF de facture** (`weasyprint` ou `reportlab`) : en-tête boutique,
   NINEA, TVA si applicable, lignes de commande, total FCFA, mention du
   paiement (Wave/OM, `transaction_id`).
4. Téléchargement depuis l'espace vendeur et envoi au client.

## Phase 4 — Dashboard rentabilité (~2 semaines)

1. **Agrégats par boutique** : chiffre d'affaires (commandes payées),
   marge par produit (ajouter `cost_price` optionnel sur `Product`),
   bénéfice net après frais de l'agrégateur (~2 %) et frais de plateforme.
2. **Alertes de stock** : seuil `low_stock_threshold` sur `Product`,
   liste « à réapprovisionner » dans l'espace vendeur.
3. **Vues vendeur** : graphiques simples (Chart.js) CA/marge par mois,
   top produits, taux de conversion panier → commande.
4. Respect des limites du plan d'abonnement (`has_analytics` sur
   `Plan` existe déjà pour verrouiller l'accès).

## Phase 5 — Notifications WhatsApp (optionnel)

Liens `wa.me` générés côté serveur à la validation de commande
(confirmation client + notification vendeur), réutilisant le numéro
Africa Style déjà en place sur la vitrine statique. Pas d'API payante
nécessaire au départ ; passer à l'API WhatsApp Business si volume.

## Ordre recommandé

Phase 1 → 2 (valeur immédiate : encaisser) → 3 (conformité) → 4 → 5.
Chaque phase est livrable indépendamment sur Render (autoDeploy) avec
migrations applicables sans interruption de service.
