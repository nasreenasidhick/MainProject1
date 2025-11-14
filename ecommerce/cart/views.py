from django.shortcuts import render, redirect
from django.views import View
from cart.models import Cart
from shop.models import Product
from cart.forms import OrderForm
from django.contrib import messages
import razorpay


class AddtoCart(View):
    def get(self, request, i):
        p = Product.objects.get(id=i)
        u = request.user
        try:
            c = Cart.objects.get(user=u, product=p)
            c.quantity+=1
            c.save()
        except:
            c = Cart.objects.create(user=u, product=p, quantity=1)
            c.save()
        return redirect('cart:cartview')


class Cartview(View):
    def get(self, request):
        u = request.user
        c = Cart.objects.filter(user=u)
        #to find the total sum
        total=0
        for i in c:
            total+=i.product.price*i.quantity

        context = {'cart': c, 'total': total}
        return render(request, 'cart.html', context)


class Cartdecrement(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        u=request.user
        try:

            c=Cart.objects.get(user=u,product=p)
            if (c.quantity > 1):
              c.quantity-=1
              c.save()
            else:
                c.delete()

        except:
            pass

        return redirect('cart:cartview')

class Cartremove(View):
    def get(self, request, i):
        p = Product.objects.get(id=i)
        u = request.user
        try:
            c = Cart.objects.get(user=u, product=p)
            c.delete()

        except:
            pass

        return redirect('cart:cartview')

def checkstock(c):
    stock=True
    for i in c:
        if i.product.stock<i.quantity:
            stock = False
            break
    else:
        stock = True
    return stock

import uuid

class Checkout(View):
    def post(self,request):
        form_instance=OrderForm(request.POST)
        if form_instance.is_valid():
            o=form_instance.save(commit=False)

            u=request.user
            o.user=u


            c=Cart.objects.filter(user=u)
            total=0
            for i in c:
                total+=i.product.price*i.quantity
            o.amount=total
            o.save()
            if(o.payment_method=="online"):
                #razorpay client connection
                client=razorpay.Client(auth=('rzp_test_RdaozAmTDiSe4o','xg70pjq9Ypu1Il3ixnpSCLfx'))
                print(client)
                #place order
                response_payment=client.order.create(dict(amount=total*100,currency='INR'))
                print(response_payment)

                id=response_payment['id']
                o.order_id=id
                o.save()
                context={'payment':response_payment}
                return render(request, 'payment.html',context)


            else:
                # order

                o.is_ordered = True
                uid=uuid.uuid4().hex[:14]
                id='order_COD'+uid
                o.order_id=id# after successful completion of order
                o.save()

                # order_item
                c = Cart.objects.filter(user=u)
                for i in c:
                    items = OrderItem.objects.create(order=o, product=i.product, quantity=i.quantity)
                    items.save()
                    items.product.stock -= items.quantity
                    items.product.save()

                # cart delection
                c.delete()
        return render(request,'payment.html')

    def get(self, request):
        u=request.user
        c = Cart.objects.filter(user=u)
        stock=checkstock(c)
        if stock:

            form_instance = OrderForm()
            context = {'form': form_instance}
            return render(request, 'checkoutform.html', context)
        else:
            messages.error(request, 'cant place order')
            return render(request,'checkoutform.html')

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.contrib.auth.models import User
from django.contrib.auth import login
from cart.models import Order,OrderItem

#to avoid csrf verification we use csrf_exempt
@method_decorator(csrf_exempt,name="dispatch")
class Payment_success(View):
    def post(self,request,i): #here i represents the username to add user into the current session
        u=User.objects.get(username=i)
        login(request,u)      #adds the user object u into sessions
        response=request.POST #after payments razorpay send payment details into success view as response
        print(response)
        id=response['razorpay_order_id']
        print(id)

        #order
        order=Order.objects.get(order_id=id)
        order.is_ordered=True    #after successful completion of order
        order.save()

        #order_item
        c=Cart.objects.filter(user=u)
        for i in c:
            o=OrderItem.objects.create(order=order,product=i.product,quantity=i.quantity)
            o.save()
            o.product.stock-=o.quantity
            o.product.save()

        #cart delection
        c.delete()



        return render(request,'payment_success.html')

class Orders(View):
    def get(self,request):
        u=request.user
        o=Order.objects.filter(user=u,is_ordered=True)
        context={'orders':o}
        return render(request,'orders.html',context)
