from django.shortcuts import render, redirect
from django.views import View
from cart.models import Cart
from shop.models import Product

class AddtoCart(View):
    def get(self, request, i):
        p = Product.objects.get(id=i)
        u = request.user
        try:
            c = Cart.objects.get(user=u, product=p)
            c.quantity = c.quantity + 1
            c.save()
        except:
            c = Cart.objects.create(user=u, product=p, quantity=1)
            c.save()
        return redirect('cart:cartview')  # make sure your urls.py matches this


class Cartview(View):
    def get(self, request):
        u = request.user
        c = Cart.objects.filter(user=u)
        context = {'cart': c}
        return render(request, 'cart.html', context)
