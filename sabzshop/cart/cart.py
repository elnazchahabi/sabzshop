import json
from django.conf import settings

class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            cart = self.session['cart'] = {}
        self.cart = cart

    def save(self):
        self.session['cart'] = self.cart
        self.session.modified = True

    def add(self, product):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 1,
                'price': product.new_price,
                'weight': product.weight
            }
        else:
            if self.cart[product_id]['quantity'] < product.inventory:
                self.cart[product_id]['quantity'] += 1
                # احتمالا نیاز باشد در صورت تغییر قیمت، قیمت در سبد هم بروزرسانی شود
                self.cart[product_id]['price'] = product.new_price
        self.save()

    def decrease(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            if self.cart[product_id]['quantity'] > 1:
                self.cart[product_id]['quantity'] -= 1
            else:
                del self.cart[product_id]
            self.save()

    def update(self, product, quantity):
        product_id = str(product.id)
        if product_id in self.cart:
            if quantity <= 0:
                del self.cart[product_id]
            elif quantity <= product.inventory:
                self.cart[product_id]['quantity'] = quantity
                self.cart[product_id]['price'] = product.new_price
            self.save()

    def get_total_price(self):
        total = 0
        for item in self.cart.values():
            total += item['price'] * item['quantity']
        return total

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def clear(self):
        self.session['cart'] = {}
        self.session.modified = True
