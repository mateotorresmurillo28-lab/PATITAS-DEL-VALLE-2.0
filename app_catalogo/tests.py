from django.test import TestCase
from django.urls import reverse
from .models import Categoria, Producto

class CatalogoDjangoTests(TestCase):
    def setUp(self):
        category=Categoria.objects.create(nombre="Accesorios",slug="accesorios")
        self.product=Producto.objects.create(nombre="Arnés",slug="arnes",descripcion="Para paseos",precio="30000.00",stock=4,categoria=category)

    def test_inicio_responde(self):
        self.assertEqual(self.client.get(reverse("inicio")).status_code,200)

    def test_producto_agotado_no_se_marca_disponible(self):
        self.product.stock=0
        self.assertEqual(self.product.estado_stock,"agotado")

    def test_producto_inexistente_muestra_404(self):
        self.assertEqual(self.client.get(reverse("catalogo:detalle",args=["no-existe"])).status_code,404)
