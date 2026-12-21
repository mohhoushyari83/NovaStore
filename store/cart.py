
class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')

        if cart is None:
            cart = self.session['cart'] = {}

        self.cart = cart

    def _make_key(self, product, color=None):
        color_id = color.id if color else 'none'
        return f'{product.id}_{color_id}'

    def add(self, product, quantity=1, color=None, override_quantity=False):
        cart_key = self._make_key(product, color)

        if cart_key not in self.cart:
            self.cart[cart_key] = {
                'product_id': product.id,
                'color_id': color.id if color else None,
                'quantity': 0,
                'price': str(
                    product.discount_price
                    if product.discount_price
                    else product.price
                ),
            }

        if override_quantity:
            self.cart[cart_key]['quantity'] = quantity
        else:
            self.cart[cart_key]['quantity'] += quantity

        self.save()

    def save(self):
        self.session['cart'] = self.cart
        self.session.modified = True

    def remove(self, product, color=None):
        cart_key = self._make_key(product, color)

        if cart_key in self.cart:
            del self.cart[cart_key]
            self.save()

        # پشتیبانی از آیتم‌های قدیمی سبد خرید
        old_key = str(product.id)

        if old_key in self.cart:
            del self.cart[old_key]
            self.save()

    def remove_by_key(self, cart_key):
        if cart_key in self.cart:
            del self.cart[cart_key]
            self.save()

    def clear(self):
        self.session['cart'] = {}
        self.session.modified = True
        self.cart = {}

    def __iter__(self):
        from .models import Product, ProductColor

        product_ids = set()

        for key, item in self.cart.items():
            product_id = item.get('product_id')

            if product_id is None:
                # پشتیبانی از سبد خرید قدیمی
                product_id = key.split('_')[0]

            try:
                product_ids.add(int(product_id))
            except (ValueError, TypeError):
                continue

        products = Product.objects.filter(id__in=product_ids)
        products_dict = {product.id: product for product in products}

        for cart_key, item in self.cart.items():
            product_id = item.get('product_id')

            if product_id is None:
                product_id = cart_key.split('_')[0]

            try:
                product_id = int(product_id)
            except (ValueError, TypeError):
                continue

            product = products_dict.get(product_id)

            if product is None:
                continue

            item_data = item.copy()
            item_data['product'] = product
            item_data['price'] = int(item_data['price'])
            item_data['total_price'] = (
                item_data['price'] * item_data['quantity']
            )
            item_data['cart_key'] = cart_key

            color_id = item_data.get('color_id')

            if color_id:
                try:
                    item_data['color'] = ProductColor.objects.get(
                        id=color_id,
                        product=product
                    )
                except ProductColor.DoesNotExist:
                    item_data['color'] = None
            else:
                item_data['color'] = None

            yield item_data

    def __len__(self):
        return sum(
            item['quantity']
            for item in self.cart.values()
        )

    def get_total_price(self):
        return sum(
            int(item['price']) * item['quantity']
            for item in self.cart.values()
        )
