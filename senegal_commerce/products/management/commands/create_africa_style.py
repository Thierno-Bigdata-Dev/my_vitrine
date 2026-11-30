import os

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from shops.models import Shop
from products.models import Category, Product

User = get_user_model()

SHOP_DATA = {
    'name': 'Africa Style',
    'description': (
        'Boutique de costumes africains : boubous brodés, bazin riche, wax, '
        'kente et bogolan cousus main par des artisans d\'Afrique de l\'Ouest. '
        'Commandes WhatsApp au +221 77 139 36 42.'
    ),
    'address': 'Sacré-Cœur 3, villa n°42',
    'city': 'Dakar',
    'phone': '+221 77 139 36 42',
    'email': 'bonjour@terangastyle.sn',
}

CATEGORIES = ['Homme', 'Femme', 'Cérémonie', 'Enfant']

PRODUCTS_DATA = [
    ('Boubou du Roi', 'Homme', 45000, 'boubou-roi', 15, True,
     'Boubou trois pièces en bazin riche brodé main, coupe ample et col majestueux. '
     'Idéal pour les grandes occasions religieuses et familiales. Bazin riche Getzner, '
     'broderies main au col et poignets, tailles S à XXL.'),
    ('Ensemble Bazin Riche', 'Homme', 38000, 'bazin-riche', 20, True,
     'Ensemble deux pièces en bazin riche teinté à la main, motifs géométriques '
     'traditionnels et finitions cousues serré. Pantalon et tunique assortis, tailles S à XL.'),
    ('Dashiki Wax', 'Homme', 18000, 'dashiki-wax', 30, True,
     'Chemise dashiki en wax authentique, col rond brodé et poche poitrine. '
     '100% coton wax, entretien machine 30°, tailles S à XXL.'),
    ('Kaftan Bogolan', 'Homme', 26000, 'kaftan-bogolan', 12, False,
     'Kaftan en bogolan malien, motifs symboliques peints à la main. '
     'Une pièce d\'exception pour les soirées culturelles, tailles M à XXL.'),
    ('Chemise Kente', 'Homme', 22000, 'chemise-kente', 18, False,
     'Chemise moderne aux motifs kente ghanéens, coupe ajustée et boutons bois. '
     'Élégance africaine contemporaine, tailles S à XL.'),
    ('Robe Ankara Pagne', 'Femme', 30000, 'robe-ankara', 15, True,
     'Robe longue en tissu ankara, taille marquée et manches pagne évasées. '
     'Tissu ankara premium, doublure coton, fermeture invisible dos, tailles 36 à 48.'),
    ('Agbada Trois Pièces', 'Cérémonie', 75000, 'agbada-trois-pieces', 5, True,
     'Agbada de cérémonie complet : chemise intérieure, tunique brodée et grande cape '
     'brodée main. Bazin riche, broderie fil or, sur mesure disponible.'),
    ('Ensemble Pagne Tissé', 'Femme', 34000, 'ensemble-pagne', 10, False,
     'Ensemble haut et jupe en pagne tissé ivoirien, couleurs éclatantes. '
     'Haut col V et jupe portefeuille, tailles 36 à 46.'),
    ('Boubou Femme Brodé', 'Femme', 42000, 'boubou-femme', 12, True,
     'Grand boubou féminin en bazin brodé, volants et broderies dorées cousus main. '
     'Foulard assorti offert, taille unique ajustable.'),
    ('Costume Pagne Tissé', 'Cérémonie', 68000, 'costume-tisse', 6, False,
     'Costume deux pièces en pagne kente tissé main, veste structurée doublée satin '
     'et pantalon droit. Pour les mariages d\'exception, sur mesure disponible.'),
    ('Ensemble Bazin Femme', 'Femme', 36000, 'ensemble-bazin-femme', 14, False,
     'Ensemble tunique et pantalon en bazin teinté, broderies ton sur ton et coupe '
     'fluide. Tailles 36 à 48.'),
    ('Tenue de Cérémonie Enfant', 'Enfant', 15000, 'tenue-ceremonie', 25, False,
     'Tenue traditionnelle pour enfant de 3 à 12 ans, boubou miniature brodé assorti '
     'au choix des parents. Bazin doux et léger, couleurs au choix.'),
]


class Command(BaseCommand):
    help = 'Créer la boutique Africa Style (costumes africains) avec son catalogue'

    def handle(self, *args, **options):
        password = os.environ.get('AFRICA_STYLE_PASSWORD')

        owner, created = User.objects.get_or_create(
            username='africa_style',
            defaults={
                'email': 'bonjour@terangastyle.sn',
                'first_name': 'Africa',
                'last_name': 'Style',
                'user_type': 'vendor',
                'phone': SHOP_DATA['phone'],
                'address': f"{SHOP_DATA['address']}, {SHOP_DATA['city']}",
            }
        )
        if created and not password:
            raise CommandError(
                "Variable AFRICA_STYLE_PASSWORD manquante : impossible de créer "
                "le vendeur africa_style. Définissez-la puis relancez la commande."
            )
        if password:
            owner.set_password(password)
            owner.save()

        shop, created = Shop.objects.get_or_create(
            name=SHOP_DATA['name'],
            defaults={**SHOP_DATA, 'owner': owner}
        )

        categories = {}
        for cat_name in CATEGORIES:
            categories[cat_name], _ = Category.objects.get_or_create(
                name=cat_name,
                defaults={'description': f'Costumes africains {cat_name.lower()}'}
            )

        nb_created = 0
        for name, cat, price, image, stock, featured, description in PRODUCTS_DATA:
            product, created = Product.objects.get_or_create(
                name=name,
                shop=shop,
                defaults={
                    'category': categories[cat],
                    'description': description,
                    'price': price,
                    'stock_quantity': stock,
                    'is_featured': featured,
                    'image': f'products/{image}.png',
                }
            )
            if created:
                nb_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Boutique Africa Style prête !\n'
                f'- Boutique : {shop.name} ({"créée" if created else "existante"})\n'
                f'- Catégories : {len(CATEGORIES)}\n'
                f'- Produits créés : {nb_created} / {len(PRODUCTS_DATA)}'
            )
        )
