# orders-pipeline

<!-- TP1 : complétez chaque section à partir du code (app/main.py, app/transform.py) et de Swagger (/docs). -->

## Contrat de données
<!-- Tableau : champ, type, règle. Source : classes OrderIn et Item dans app/main.py -->

| Champ    | Type    | Règle  | Exemple   |

| `sku`   | string  | Obligatoire |"SKU-001" |
| `qty`  | integer | Obligatoire |2          |
| `unit_price`| number  | Obligatoire | 19.9       |



Champ	     Type	Règle	     Exemple
order_id	string	Obligatoire	"ORD-1001"
customer_id	string	Obligatoire	"CUST-42"
currency	string	Optionnel, valeur par défaut "EUR"	"EUR"
items	array	Obligatoire, liste d'objets Item (voir tableau ci-dessus)	[{"sku": "SKU-001", "qty": 2, "unit_price": 19.9}]


## Exemple de requête
<!-- Commande curl d'une commande valide. Source : Swagger, POST /orders, "Try it out" -->
curl -X 'POST' \
  'https://glorious-space-orbit-77446q7g96x4h7q7-8000.app.github.dev/orders' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "order_id": "ORD-1001",
  "customer_id": "CUST-42",
  "currency": "EUR",
  "items": [
    {
      "sku": "SKU-001",
      "qty": 2,
      "unit_price": 19.9
    }
  ]
}'
## Réponses
<!-- Codes 201, 422, 503 et leur signification. Source : fonction ingest() dans app/main.py -->


code 201 : (Successful Response)
{
  "job_id": "2a31b301-3d34-4e4d-afd4-50cd08efbbd4",
  "order_id": "ORD-1001",
  "customer_id": "CUST-42",
  "currency": "EUR",
  "total": 39.8,
  "items_count": 1
}

code 422 : 

{
  "detail": [
    {
      "loc": [
        "string",
        0
      ],
      "msg": "string",
      "type": "string",
      "input": "string",
      "ctx": {}
    }
  ]
}

## Règles de rejet
<!-- Une ligne par règle. Source : fonction clean_order() dans app/transform.py -->
## Règles de rejet

La fonction `clean_order()` de `app/main.py` applique trois règles de validation :

- **Règle 1 :** une commande doit contenir au moins un article (`items` non vide), sinon elle est rejetée avec `InvalidOrder("commande sans ligne")`.
- **Règle 2 :** la quantité (`qty`) doit être supérieure à zéro et le prix (`unit_price`) positif ou nul, sinon elle est rejetée avec `InvalidOrder("quantité ou prix invalide")`.
- **Règle 3 :** la devise doit appartenir à `SUPPORTED_CURRENCIES`, sinon elle est rejetée avec `InvalidOrder("devise non supportée")`.

Si la commande est valide, `clean_order()` normalise les identifiants, met la devise en majuscules et retourne un objet `CleanOrder` contenant le montant total et le nombre d'articles.

La fonction `compute_total()` calcule le montant total en multipliant la quantité par le prix unitaire de chaque article, avec un arrondi à deux décimales.